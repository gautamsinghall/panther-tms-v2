from datetime import date
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db, get_current_tenant
from app.auth.dependencies import (
    require_permission,
    get_current_user,
    get_current_office,
    check_entitlement_limit,
    is_admin_user,
    get_effective_role,
    _matches_permission,
    resolve_office_scope,
    resolve_write_office_id,
    ensure_record_office_access,
)
from app.core.cache import cached_tenant_call
from app.core.errors import ForbiddenException
from app.control.models import Tenant
from app.tenant_db.models import User, Branch, BankStatementImport, BankStatementLine, CompanyBankAccount, CompanyVehicle, Voucher
from app.modules.accounts import schemas, service, master_ledger_service, bank_statement_service
from app.services.activity_logger import log_activity

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"],
    dependencies=[Depends(require_permission("accounts", "*", "view"))],
)


VOUCHER_TYPE_TO_FEATURE = {
    "TRANSPORT_INVOICE": "transport_invoice",
    "GENERAL_INVOICE": "general_invoice",
    "RECEIPT_VOUCHER": "receipt_voucher",
    "PAYMENT_VOUCHER": "payment_voucher",
    "PAYMENT_ATH": "payment_voucher",
    "ATH_PAYMENT": "payment_voucher",
    "PAYMENT_BTH": "payment_voucher",
    "BTH_PAYMENT": "payment_voucher",
    "PROFORMA_INVOICE": "proforma_invoice",
    "NORMAL_PURCHASE": "purchases",
    "GENERAL_PURCHASE": "purchases",
    "CONTRA_VOUCHER": "contra_voucher",
    "CREDIT_NOTE": "credit_debit_notes",
    "DEBIT_NOTE": "credit_debit_notes",
    "JOURNAL_VOUCHER": "journal_voucher",
}


def require_accounts_permission(permission: str = "view", feature: Optional[str] = None):
    async def _check(
        current_user: User = Depends(get_current_user),
        current_office: Optional[Branch] = Depends(get_current_office),
    ):
        if is_admin_user(current_user):
            return current_user
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException(f"Access denied to accounts.{feature or '*'}.{permission}")
        if feature:
            has_perm = any(
                _matches_permission("accounts", feature, permission, p.module, p.feature, p.permission, p.is_allowed)
                for p in effective_role.permissions
            )
            if not has_perm:
                raise ForbiddenException(f"Access denied. Missing permission: accounts.{feature}.{permission}")
            return current_user
        allowed_mods = ("accounts", "reports", "transport_reports", "fleet") if permission == "view" else ("accounts", "reports", "transport_reports")
        has_any = any(
            any(
                _matches_permission(mod, "*", permission, p.module, p.feature, p.permission, p.is_allowed)
                for mod in allowed_mods
            )
            for p in effective_role.permissions
        )
        if not has_any:
            raise ForbiddenException(f"Access denied. Missing permission: accounts.*.{permission}")
        return current_user
    return _check


def map_voucher_response(v) -> schemas.VoucherResponse:
    resp = schemas.VoucherResponse.model_validate(v)
    resp.lr_number = v.lr.lr_number if v.lr else None
    resp.hire_challan_number = v.hire_challan.challan_number if v.hire_challan else None
    resp.irn = v.einvoice.irn if v.einvoice else None
    resp.irn_status = v.einvoice.status if v.einvoice else None
    resp.issuing_office_id = v.issuing_office_id
    resp.issuing_office_name = v.issuing_office.name if getattr(v, "issuing_office", None) else None
    resp.billing_client_name = v.billing_client.name if getattr(v, "billing_client", None) else None
    resp.vendor_name = v.vendor.name if getattr(v, "vendor", None) else None
    resp.driver_name = v.driver.name if getattr(v, "driver", None) else None
    resp.party_gstin = (
        v.party_gstin or (
            v.billing_client.gstin if getattr(v, "billing_client", None) and v.billing_client.gstin
            else (v.vendor.gstin if getattr(v, "vendor", None) and v.vendor.gstin else None)
        )
    )
    resp.due_date = v.due_date
    resp.credit_period_days = v.credit_period_days
    resp.paid_amount = v.paid_amount or Decimal("0.00")
    resp.balance_amount = v.balance_amount if v.balance_amount is not None else v.net_amount
    resp.payment_status = v.payment_status or "UNPAID"
    resp.gst_treatment = v.gst_treatment or "FCM"
    resp.place_of_supply = v.place_of_supply
    resp.tax_breakup = v.tax_breakup or {}
    resp.attachment_url = getattr(v, "attachment_url", None)
    resp.itc_eligibility = getattr(v, "itc_eligibility", "ELIGIBLE") or "ELIGIBLE"
    resp.note_category = getattr(v, "note_category", None)
    resp.reason_code = getattr(v, "reason_code", None)
    resp.against_voucher_id = getattr(v, "against_voucher_id", None)
    try:
        resp.against_voucher_number = v.against_voucher.voucher_number if (resp.against_voucher_id and v.against_voucher) else None
    except Exception:
        resp.against_voucher_number = None

    # Map item details
    for idx, itm in enumerate(v.items):
        if idx < len(resp.items):
            resp.items[idx].charge_head_name = itm.charge_head.name if itm.charge_head else None
            resp.items[idx].tax_category_name = itm.tax_category.name if itm.tax_category else None

    # Map ledger entry accounts
    for idx, ent in enumerate(v.ledger_entries):
        if idx < len(resp.ledger_entries):
            resp.ledger_entries[idx].account_name = ent.account.name if ent.account else None

    # Map bill allocations (both received against this invoice, and made by this receipt)
    allocs = []
    try:
        if hasattr(v, "bill_allocations") and v.bill_allocations:
            allocs.extend(v.bill_allocations)
    except Exception:
        pass
    try:
        if hasattr(v, "allocations_made") and v.allocations_made:
            allocs.extend(v.allocations_made)
    except Exception:
        pass
    if allocs:
        items = []
        for ba in allocs:
            v_num = None
            inv_num = None
            try:
                v_num = ba.voucher.voucher_number if ba.voucher else None
            except Exception:
                pass
            try:
                inv_num = ba.invoice.voucher_number if ba.invoice else None
            except Exception:
                pass
            items.append(
                schemas.BillAllocationResponse(
                    id=ba.id,
                    voucher_id=ba.voucher_id,
                    invoice_id=ba.invoice_id,
                    allocated_amount=ba.allocated_amount,
                    tds_amount=ba.tds_amount,
                    discount_amount=ba.discount_amount,
                    total_settled=ba.total_settled,
                    adjustment_type=ba.adjustment_type,
                    notes=ba.notes,
                    created_at=ba.created_at,
                    voucher_number=v_num,
                    invoice_number=inv_num,
                )
            )
        resp.bill_allocations = items

    return resp


@router.get("/vouchers", response_model=List[schemas.VoucherResponse])
async def list_vouchers(
    voucher_type: Optional[str] = Query(None, description="Filter by VoucherType (supports comma-separated list)"),
    lr_id: Optional[int] = Query(None, description="Filter by LR ID"),
    limit: Optional[int] = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
):
    if not is_admin_user(current_user):
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException("Access denied to accounts.vouchers.view")

        req_types = [t.strip().upper() for t in voucher_type.split(",") if t.strip()] if voucher_type else []
        target_feats = [VOUCHER_TYPE_TO_FEATURE.get(vt) for vt in req_types if VOUCHER_TYPE_TO_FEATURE.get(vt)]
        if target_feats:
            for tf in set(target_feats):
                has_perm = any(
                    _matches_permission("accounts", tf, "view", p.module, p.feature, p.permission, p.is_allowed)
                    for p in effective_role.permissions
                )
                if not has_perm:
                    raise ForbiddenException(f"Access denied. Missing permission: accounts.{tf}.view")
        else:
            has_any = any(
                _matches_permission("accounts", "*", "view", p.module, p.feature, p.permission, p.is_allowed)
                for p in effective_role.permissions
            )
            if not has_any:
                raise ForbiddenException("Access denied. Missing permission in accounts.")

    office_id = resolve_office_scope(current_office, current_user)
    include_unassigned = False
    vouchers = await service.get_vouchers(
        session,
        voucher_type=voucher_type,
        lr_id=lr_id,
        office_id=office_id,
        include_unassigned=include_unassigned,
        limit=limit,
        offset=offset,
    )
    return [map_voucher_response(v) for v in vouchers]


@router.get("/vouchers/{voucher_id}", response_model=schemas.VoucherResponse)
async def get_voucher(
    voucher_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    voucher = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(voucher.issuing_office_id, current_office, current_user)
    return map_voucher_response(voucher)


@router.post("/vouchers", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_voucher(
    data: schemas.VoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
):
    if not is_admin_user(current_user):
        effective_role = get_effective_role(current_user, current_office.id if current_office else None)
        if not effective_role or not effective_role.permissions:
            raise ForbiddenException("Access denied to accounts.vouchers.create")
        
        target_feat = VOUCHER_TYPE_TO_FEATURE.get(data.voucher_type.upper(), "general_invoice")
        has_perm = any(
            _matches_permission("accounts", target_feat, "create", p.module, p.feature, p.permission, p.is_allowed)
            for p in effective_role.permissions
        )
        if not has_perm:
            raise ForbiddenException(f"Access denied. Missing permission: accounts.{target_feat}.create")

    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.post_voucher(session, data, office_id=office_id)
    await log_activity(
        db=session,
        user=current_user,
        action="VOUCHER_CREATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": voucher.voucher_number,
            "voucher_type": voucher.voucher_type,
            "total_amount": float(voucher.total_amount or 0),
            "party_name": voucher.party_name,
        },
    )
    return map_voucher_response(voucher)


@router.post("/transport-invoices", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_transport_invoice(
    data: schemas.TransportInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "transport_invoice", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_transport_invoice_from_lr(session, data, office_id=office_id)
    await log_activity(
        db=session,
        user=current_user,
        action="INVOICE_CREATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": voucher.voucher_number,
            "total_amount": float(voucher.total_amount or 0),
            "lr_id": data.lr_id,
        },
    )
    return map_voucher_response(voucher)


@router.put("/transport-invoices/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_transport_invoice_endpoint(
    voucher_id: int,
    data: schemas.TransportInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "transport_invoice", "edit")),
):
    """
    Update an unpaid, unsettled transport invoice and refresh its double-entry ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    voucher = await service.update_transport_invoice(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="INVOICE_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": voucher.voucher_number,
            "total_amount": float(voucher.total_amount or 0),
            "net_amount": float(voucher.net_amount or 0),
            "lr_id": data.lr_id,
        },
    )
    return map_voucher_response(voucher)

@router.get("/billing-clients/with-due-bills", response_model=List[schemas.BillingClientDueBillSummary])
async def get_billing_clients_with_due_bills_endpoint(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "view")),
):
    """
    Get all billing clients with tagged due bills (unpaid or partially paid sales/transport invoices),
    along with their total outstanding amount and bill counts.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_billing_clients_with_due_bills(session, office_id=office_id)


@router.get("/billing-clients/{client_id}/open-invoices", response_model=List[schemas.OpenInvoiceItem])
async def get_client_open_invoices(
    client_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "view")),
):
    """
    Get unpaid or partially-paid transport and sales invoices for a billing client,
    ordered FIFO for bill-by-bill settlement.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_open_invoices_for_client(session, client_id, office_id=office_id)


@router.post("/receipt-vouchers", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_receipt_voucher_endpoint(
    data: schemas.ReceiptVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "create")),
):
    """
    Record and post a customer receipt voucher with multi-bill allocation,
    customer advance handling, Sec 194C/194J TDS deduction, cash discount,
    and balanced double-entry ledger postings.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    receipt = await service.create_receipt_voucher(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="RECEIPT_POSTED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(receipt.id),
        entity_identifier=receipt.voucher_number,
        office_id=receipt.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": receipt.voucher_number,
            "party_name": receipt.party_name,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
            "discount_amount": float(data.discount_amount or 0),
            "receipt_type": data.receipt_type,
            "payment_mode": data.payment_mode,
            "allocations_count": len(data.allocations),
        },
    )
    return map_voucher_response(receipt)


@router.put("/receipt-vouchers/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_receipt_voucher_endpoint(
    voucher_id: int,
    data: schemas.ReceiptVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "edit")),
):
    """
    Update an existing customer receipt voucher with revised allocations/amounts
    and refresh balanced double-entry ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    receipt = await service.update_receipt_voucher(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="RECEIPT_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(receipt.id),
        entity_identifier=receipt.voucher_number,
        office_id=receipt.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": receipt.voucher_number,
            "party_name": receipt.party_name,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
            "discount_amount": float(data.discount_amount or 0),
            "receipt_type": data.receipt_type,
            "payment_mode": data.payment_mode,
            "allocations_count": len(data.allocations),
        },
    )
    return map_voucher_response(receipt)


@router.post("/transport-invoices/{invoice_id}/payments", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice_payment(
    invoice_id: int,
    data: schemas.ReceiptAgainstInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    existing_inv = await service.get_voucher_by_id(session, invoice_id)
    ensure_record_office_access(existing_inv.issuing_office_id, current_office, current_user)
    office_id = existing_inv.issuing_office_id or resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    data.invoice_id = invoice_id
    receipt = await service.create_receipt_against_invoice(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_RECEIVED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(receipt.id),
        entity_identifier=receipt.voucher_number,
        office_id=receipt.issuing_office_id or office_id,
        details_json={
            "invoice_id": invoice_id,
            "receipt_number": receipt.voucher_number,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
        },
    )
    return map_voucher_response(receipt)


@router.post("/purchases", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_purchase_bill_endpoint(
    data: schemas.PurchaseBillCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "purchases", "create")),
):
    """
    Record and post a vendor purchase bill with itemized SAC/HSN lines,
    automatic intra/inter-state Input GST calculation, ITC eligibility check,
    RCM treatment, and balanced double-entry ledger postings.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_purchase_bill(
        session, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PURCHASE_BILL_RECORDED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "bill_number": data.bill_number,
            "vendor_name": voucher.party_name,
            "total_amount": float(voucher.total_amount),
            "tax_amount": float(voucher.tax_amount),
            "net_amount": float(voucher.net_amount),
            "purchase_category": data.purchase_category,
        },
    )
    return map_voucher_response(voucher)


@router.put("/purchases/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_purchase_bill_endpoint(
    voucher_id: int,
    data: schemas.PurchaseBillCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "purchases", "edit")),
):
    """
    Update an existing vendor purchase bill with itemized SAC/HSN lines
    and refresh balanced double-entry ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    voucher = await service.update_purchase_bill(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PURCHASE_BILL_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "bill_number": data.bill_number,
            "vendor_name": voucher.party_name,
            "total_amount": float(voucher.total_amount),
            "tax_amount": float(voucher.tax_amount),
            "net_amount": float(voucher.net_amount),
            "purchase_category": data.purchase_category,
        },
    )
    return map_voucher_response(voucher)


@router.post("/purchases/{voucher_id}/payments", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_purchase_bill_payment_endpoint(
    voucher_id: int,
    data: schemas.PurchasePaymentCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "create")),
):
    """
    Records supplier payment against an existing purchase bill with bill-wise settlement,
    Section 194C / 194J / 194Q TDS deduction, and cash discount received.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    existing_purch = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing_purch.issuing_office_id, current_office, current_user)
    office_id = existing_purch.issuing_office_id or resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    pmt = await service.create_payment_against_purchase(
        session, purchase_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PURCHASE_BILL_PAID",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(pmt.id),
        entity_identifier=pmt.voucher_number,
        office_id=pmt.issuing_office_id or office_id,
        details_json={
            "purchase_voucher_id": voucher_id,
            "payment_voucher_number": pmt.voucher_number,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
            "discount_amount": float(data.discount_amount or 0),
        },
    )
    return map_voucher_response(pmt)


@router.get("/vendors/with-due-bills", response_model=List[schemas.VendorDueBillSummary])
async def get_vendors_with_due_bills_endpoint(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "view")),
):
    """
    Get all vendors with tagged due bills (unpaid or partially paid purchase bills),
    along with their total outstanding amount and bill counts.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_vendors_with_due_bills(session, office_id=office_id)


@router.get("/vendors/{vendor_id}/open-bills", response_model=List[schemas.OpenBillItem])
async def get_vendor_open_bills(
    vendor_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "view")),
):
    """
    Get unpaid or partially-paid purchase bills and vendor invoices,
    ordered FIFO for bill-by-bill settlement.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_open_bills_for_vendor(session, vendor_id, office_id=office_id)


@router.post("/payment-vouchers", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_payment_voucher_endpoint(
    data: schemas.PaymentVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "create")),
):
    """
    Record and post a business payment voucher with multi-bill allocation,
    Hire Challan truck hire settlement, driver advances, direct expenses,
    TDS deduction, vendor discounts, and balanced double-entry ledger postings.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    pmt = await service.create_payment_voucher(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_POSTED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(pmt.id),
        entity_identifier=pmt.voucher_number,
        office_id=pmt.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": pmt.voucher_number,
            "party_name": pmt.party_name,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
            "discount_amount": float(data.discount_amount or 0),
            "payment_type": data.payment_type,
            "payment_mode": data.payment_mode,
            "allocations_count": len(data.allocations),
            "hire_challan_id": data.hire_challan_id,
        },
    )
    return map_voucher_response(pmt)


@router.put("/payment-vouchers/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_payment_voucher_endpoint(
    voucher_id: int,
    data: schemas.PaymentVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "edit")),
):
    """
    Update an existing payment voucher with revised bill allocations/amounts
    and refresh balanced double-entry ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    pmt = await service.update_payment_voucher(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(pmt.id),
        entity_identifier=pmt.voucher_number,
        office_id=pmt.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": pmt.voucher_number,
            "party_name": pmt.party_name,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
            "discount_amount": float(data.discount_amount or 0),
            "payment_type": data.payment_type,
            "payment_mode": data.payment_mode,
            "allocations_count": len(data.allocations),
            "hire_challan_id": data.hire_challan_id,
        },
    )
    return map_voucher_response(pmt)


@router.get("/contra/accounts", response_model=List[schemas.ContraAccountItem])
async def get_contra_eligible_accounts_endpoint(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "contra_voucher", "view")),
):
    """
    Get eligible Bank and Cash accounts with live double-entry balances for Contra transfers.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_contra_eligible_accounts(session, office_id=office_id)


@router.post("/contra-vouchers", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_contra_voucher_endpoint(
    data: schemas.ContraVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "contra_voucher", "create")),
):
    """
    Record and post an internal funds transfer Contra Voucher:
    Cash to Bank, Bank to Cash, Bank to Bank, Cash to Cash.
    Strict double-entry balance with zero trading P&L or GST distortion.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    contra = await service.create_contra_voucher(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="CONTRA_POSTED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(contra.id),
        entity_identifier=contra.voucher_number,
        office_id=contra.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": contra.voucher_number,
            "party_name": contra.party_name,
            "contra_type": data.contra_type,
            "amount": float(data.amount),
            "bank_charges": float(data.bank_charges or 0),
            "source_account_id": data.source_account_id,
            "destination_account_id": data.destination_account_id,
            "transfer_mode": data.transfer_mode,
            "reference_number": data.reference_number,
        },
    )
    return map_voucher_response(contra)


@router.put("/contra-vouchers/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_contra_voucher_endpoint(
    voucher_id: int,
    data: schemas.ContraVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "contra_voucher", "edit")),
):
    """
    Update an internal funds transfer Contra Voucher and refresh balanced ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    contra = await service.update_contra_voucher(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="CONTRA_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(contra.id),
        entity_identifier=contra.voucher_number,
        office_id=contra.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": contra.voucher_number,
            "party_name": contra.party_name,
            "contra_type": data.contra_type,
            "amount": float(data.amount),
            "bank_charges": float(data.bank_charges or 0),
            "source_account_id": data.source_account_id,
            "destination_account_id": data.destination_account_id,
            "transfer_mode": data.transfer_mode,
            "reference_number": data.reference_number,
        },
    )
    return map_voucher_response(contra)


@router.post("/general-invoices", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_general_invoice_endpoint(
    data: schemas.GeneralInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "general_invoice", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_general_invoice(session, data, office_id=office_id)
    await log_activity(
        db=session,
        user=current_user,
        action="INVOICE_CREATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": voucher.voucher_number,
            "total_amount": float(voucher.total_amount or 0),
            "billing_client_id": data.billing_client_id,
        },
    )
    return map_voucher_response(voucher)


@router.put("/general-invoices/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_general_invoice_endpoint(
    voucher_id: int,
    data: schemas.GeneralInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "general_invoice", "edit")),
):
    """
    Update an unpaid, unsettled general invoice and refresh its double-entry ledger postings.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    voucher = await service.update_general_invoice(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="INVOICE_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        office_name=current_office.name if current_office else None,
        office_code=current_office.code if current_office else None,
        details_json={
            "voucher_number": voucher.voucher_number,
            "total_amount": float(voucher.total_amount or 0),
            "net_amount": float(voucher.net_amount or 0),
            "billing_client_id": data.billing_client_id,
        },
    )
    return map_voucher_response(voucher)


@router.post("/general-invoices/{invoice_id}/payments", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_general_invoice_payment(
    invoice_id: int,
    data: schemas.ReceiptAgainstInvoiceCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "receipt_voucher", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    existing_inv = await service.get_voucher_by_id(session, invoice_id)
    ensure_record_office_access(existing_inv.issuing_office_id, current_office, current_user)
    office_id = existing_inv.issuing_office_id or resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    data.invoice_id = invoice_id
    receipt = await service.create_receipt_against_invoice(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_RECEIVED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(receipt.id),
        entity_identifier=receipt.voucher_number,
        office_id=receipt.issuing_office_id or office_id,
        details_json={
            "invoice_id": invoice_id,
            "receipt_number": receipt.voucher_number,
            "amount": float(data.amount),
            "tds_amount": float(data.tds_amount or 0),
        },
    )
    return map_voucher_response(receipt)


@router.post("/payments/ath", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_ath_payment(
    data: schemas.ATHPaymentCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_ath_payment(session, data, office_id=office_id)
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_VOUCHER_CREATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "voucher_type": "ATH",
            "amount": float(data.amount or 0),
            "lr_id": data.lr_id,
        },
    )
    return map_voucher_response(voucher)


@router.post("/payments/bth", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_bth_payment(
    data: schemas.BTHPaymentCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: bool = Depends(require_permission("accounts", "payment_voucher", "create")),
):
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_bth_payment(session, data, office_id=office_id)
    await log_activity(
        db=session,
        user=current_user,
        action="PAYMENT_VOUCHER_CREATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id or office_id,
        details_json={
            "voucher_number": voucher.voucher_number,
            "voucher_type": "BTH",
            "amount": float(data.amount or 0),
            "lr_id": data.lr_id,
        },
    )
    return map_voucher_response(voucher)


@router.get("/credit-debit-notes/eligible-invoices", response_model=List[schemas.EligibleInvoiceItem])
async def get_eligible_invoices_for_note_endpoint(
    party_type: str = Query(..., description="CUSTOMER or VENDOR"),
    party_id: int = Query(..., description="Billing client ID or Vendor ID"),
    category: Optional[str] = Query(None, description="Note Category"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view", "credit_debit_notes")),
):
    """
    Fetch invoices / bills eligible for credit or debit note adjustments.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.get_eligible_invoices_for_note(
        session, party_type=party_type, party_id=party_id, category=category, office_id=office_id
    )


@router.post("/credit-debit-notes", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_credit_debit_note_endpoint(
    data: schemas.CreditDebitNoteCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    tenant: Tenant = Depends(get_current_tenant),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: User = Depends(require_accounts_permission("create", "credit_debit_notes")),
):
    """
    Record and post a Tally Prime compliant Credit Note or Debit Note.
    Supports Sales Credit/Debit Notes and Purchase Debit/Credit Notes with double-entry ledger effects.
    """
    await check_entitlement_limit(tenant, session, "max_vouchers_per_month")
    office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    note = await service.create_credit_debit_note(
        session, data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="CREDIT_DEBIT_NOTE_POSTED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(note.id),
        entity_identifier=note.voucher_number,
        office_id=note.issuing_office_id or office_id,
        details_json={
            "note_number": note.voucher_number,
            "note_type": note.voucher_type,
            "note_category": note.note_category,
            "net_amount": float(note.net_amount),
            "against_voucher_id": note.against_voucher_id,
        },
    )
    return map_voucher_response(note)


@router.put("/credit-debit-notes/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_credit_debit_note_endpoint(
    voucher_id: int,
    data: schemas.CreditDebitNoteCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(get_current_user),
    _perm: User = Depends(require_accounts_permission("edit", "credit_debit_notes")),
):
    """
    Update an existing Credit Note or Debit Note and refresh balanced double-entry ledger effects.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    note = await service.update_credit_debit_note(
        session, voucher_id=voucher_id, data=data, office_id=office_id, user_id=current_user.id
    )
    await log_activity(
        db=session,
        user=current_user,
        action="CREDIT_DEBIT_NOTE_UPDATED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(note.id),
        entity_identifier=note.voucher_number,
        office_id=note.issuing_office_id or office_id,
        details_json={
            "note_number": note.voucher_number,
            "note_type": note.voucher_type,
            "note_category": note.note_category,
            "net_amount": float(note.net_amount),
            "against_voucher_id": note.against_voucher_id,
        },
    )
    return map_voucher_response(note)


@router.post("/vouchers/{voucher_id}/void", response_model=schemas.VoucherResponse)
async def void_voucher_endpoint(
    voucher_id: int,
    data: schemas.VoidVoucherRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_tenant_db),
    _perm: User = Depends(require_accounts_permission("edit")),
):
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    voucher = await service.void_voucher(session, voucher_id, data, user_id=current_user.id)
    await log_activity(
        db=session,
        user=current_user,
        action="VOUCHER_VOIDED",
        module="accounts",
        entity_type="Voucher",
        entity_id=str(voucher.id),
        entity_identifier=voucher.voucher_number,
        office_id=voucher.issuing_office_id,
        details=f"Voided voucher {voucher.voucher_number}: {data.void_reason}",
        details_json={"reason": data.void_reason},
    )
    return map_voucher_response(voucher)


# ==============================================================================
# Master Ledger Endpoints (Accounts -> Master Ledger)
# ==============================================================================

@router.get("/master-ledger/summary", response_model=schemas.MasterLedgerOverviewResponse)
async def get_master_ledger_summary(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Overview financial metrics for Billing Clients, Vendors, and Drivers categories.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"ac:ml_sum:{office_id if office_id is not None else 'all'}",
        30,
        lambda: master_ledger_service.get_master_ledger_summary(
            session, office_id=office_id, include_unassigned=False
        ),
    )


@router.get("/master-ledger/billing-clients", response_model=List[schemas.BillingClientLedgerListItem])
async def list_billing_client_ledgers(
    search: Optional[str] = Query(None, description="Search client name, code, phone, gstin"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List all billing clients with opening balance, total debits, total credits,
    and current outstanding receivables.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.list_billing_client_ledgers(
        session, office_id=office_id, include_unassigned=False, search=search
    )


@router.get("/master-ledger/billing-clients/{client_id}", response_model=schemas.DetailedLedgerResponse)
async def get_billing_client_ledger_detail(
    client_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search voucher or reference number"),
    tx_type: Optional[str] = Query(None, description="Filter voucher type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Detailed chronological ledger statement for an individual billing client.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_billing_client_ledger_detail(
        session,
        client_id=client_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
        include_unassigned=False,
    )


@router.get("/master-ledger/vendors", response_model=List[schemas.VendorLedgerListItem])
async def list_vendor_ledgers(
    search: Optional[str] = Query(None, description="Search vendor name, phone, gstin, pan"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List all vendors with opening balance, total debits, total credits,
    and outstanding payables.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"ac:ml_vend:{office_id if office_id is not None else 'all'}:{search or ''}",
        30,
        lambda: master_ledger_service.list_vendor_ledgers(
            session, office_id=office_id, include_unassigned=False, search=search
        ),
    )


@router.get("/master-ledger/vendors/{vendor_id}", response_model=schemas.DetailedLedgerResponse)
async def get_vendor_ledger_detail(
    vendor_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search voucher or reference number"),
    tx_type: Optional[str] = Query(None, description="Filter transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Detailed chronological ledger statement for an individual vendor.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_vendor_ledger_detail(
        session,
        vendor_id=vendor_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
        include_unassigned=False,
    )


@router.get("/master-ledger/drivers", response_model=List[schemas.DriverLedgerListItem])
async def list_driver_ledgers(
    search: Optional[str] = Query(None, description="Search driver name, phone, license"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List all drivers with opening balance, total advances, total settled expenses,
    and current recoverable / payable balance.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await cached_tenant_call(
        session,
        f"ac:ml_drv:{office_id if office_id is not None else 'all'}:{search or ''}",
        30,
        lambda: master_ledger_service.list_driver_ledgers(
            session, office_id=office_id, include_unassigned=False, search=search
        ),
    )


@router.get("/master-ledger/drivers/{driver_id}", response_model=schemas.DetailedLedgerResponse)
async def get_driver_ledger_detail(
    driver_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search reference or particulars"),
    tx_type: Optional[str] = Query(None, description="Filter transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Detailed chronological ledger statement for an individual driver.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_driver_ledger_detail(
        session,
        driver_id=driver_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
        include_unassigned=False,
    )


@router.get("/master-ledger/staff-imprest", response_model=List[schemas.StaffImprestLedgerListItem])
async def list_staff_imprest_ledgers(
    search: Optional[str] = Query(None, description="Search employee name, code, dept, phone"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List all Staff Imprest & Operating Float ledgers under Current Assets
    bound to Indian Accounting Standards and Tally Prime hierarchy with live balances.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.list_staff_imprest_ledgers(
        session,
        office_id=office_id,
        include_unassigned=False,
        search=search,
    )


@router.get("/master-ledger/staff-imprest/{employee_id}", response_model=schemas.DetailedLedgerResponse)
async def get_staff_imprest_ledger_detail(
    employee_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search particulars or voucher number"),
    tx_type: Optional[str] = Query(None, description="Filter transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Detailed chronological ledger statement for an individual employee staff imprest account.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_staff_imprest_ledger_detail(
        session,
        employee_id=employee_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
        include_unassigned=False,
    )


@router.get("/master-ledger/duties-and-taxes", response_model=List[schemas.DutiesAndTaxesLedgerListItem])
async def list_duties_and_taxes_ledgers(
    search: Optional[str] = Query(None, description="Search GST or TDS tax ledger name or code"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List all statutory Duties & Taxes ledgers (GST Output/Input/RCM, TDS u/s 194C/194J/194Q, TCS)
    bound to Indian Accounting Standards and Tally Prime hierarchy with live balances across all vouchers.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.list_duties_and_taxes_ledgers(
        session, office_id=office_id, search=search
    )


@router.get("/master-ledger/accounts/{account_id}", response_model=schemas.DetailedLedgerResponse)
async def get_generic_account_ledger_detail(
    account_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search particulars or voucher number"),
    tx_type: Optional[str] = Query(None, description="Filter transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Universal chronological ledger statement for ANY ledger in the chart of accounts,
    including all Duties & Taxes ledgers, Revenue, Expense, Cash, Bank, and Party accounts.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_generic_account_ledger_detail(
        session,
        account_id=account_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
    )


@router.post("/master-ledger/verify-hierarchy", response_model=schemas.HierarchyVerificationResponse)
@router.get("/master-ledger/verify-hierarchy", response_model=schemas.HierarchyVerificationResponse)
async def verify_chart_of_accounts_hierarchy(
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Explicitly audit, verify, and heal the Chart of Accounts hierarchy per Indian Accounting Law
    Standards (AS / Ind AS & Schedule III) and Tally Prime.
    Ensures all primary groups, groups in primary, subgroups in groups, and default ledgers
    (GST, TDS, TCS, etc.) are correctly bound and synchronized.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.verify_and_heal_chart_of_accounts(session, office_id=office_id)


# ==============================================================================
# Company Bank Accounts Endpoints
# ==============================================================================

@router.get("/bank-accounts", response_model=List[schemas.CompanyBankAccountResponse])
async def list_company_bank_accounts(
    office_id: Optional[int] = Query(None, description="Filter by issuing office"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    account_type: Optional[str] = Query(None, description="Filter by account type"),
    bank_name: Optional[str] = Query(None, description="Filter by bank name"),
    search: Optional[str] = Query(None, description="Search bank, branch, account number"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None and scoped_office_id is not None and office_id != scoped_office_id:
        raise ForbiddenException("Access denied for requested issuing office.")
    effective_office_id = scoped_office_id if scoped_office_id is not None else office_id
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await service.list_company_bank_accounts(
        session,
        office_id=effective_office_id,
        search=search,
        is_active=is_active,
        account_type=account_type,
        bank_name=bank_name,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


@router.post("/bank-accounts", response_model=schemas.CompanyBankAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_company_bank_account(
    data: schemas.CompanyBankAccountCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    data.issuing_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    return await service.create_company_bank_account(session, data, user_id=current_user.id)


@router.get("/bank-accounts/ifsc/{ifsc_code}", response_model=schemas.IFSCDetailsResponse)
async def lookup_ifsc_endpoint(
    ifsc_code: str,
    _perm: User = Depends(require_accounts_permission("view")),
):
    return await service.lookup_ifsc(ifsc_code)


@router.get("/bank-accounts/default/{office_id}", response_model=Optional[schemas.CompanyBankAccountResponse])
async def get_default_bank_account_for_office_endpoint(
    office_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    ensure_record_office_access(office_id, current_office, current_user)
    ba = await service.get_default_bank_account_for_office(session, office_id)
    if not ba:
        return None
    return await service.get_company_bank_account(session, ba.id, is_admin=True)


@router.get("/bank-accounts/{bank_account_id}", response_model=schemas.CompanyBankAccountResponse)
async def get_company_bank_account(
    bank_account_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    ba = await service.get_company_bank_account(
        session,
        bank_account_id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )
    ensure_record_office_access(ba.issuing_office_id, current_office, current_user)
    return ba


@router.put("/bank-accounts/{bank_account_id}", response_model=schemas.CompanyBankAccountResponse)
async def update_company_bank_account(
    bank_account_id: int,
    data: schemas.CompanyBankAccountUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("edit")),
):
    existing = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await service.update_company_bank_account(
        session,
        bank_account_id,
        data,
        user_id=current_user.id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


@router.patch("/bank-accounts/{bank_account_id}/toggle-status", response_model=schemas.CompanyBankAccountResponse)
async def toggle_company_bank_account_status(
    bank_account_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("edit")),
):
    existing = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await service.toggle_bank_account_status(
        session,
        bank_account_id,
        user_id=current_user.id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


@router.patch("/bank-accounts/{bank_account_id}/set-default", response_model=schemas.CompanyBankAccountResponse)
async def set_default_company_bank_account(
    bank_account_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("edit")),
):
    existing = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await service.set_default_bank_account(
        session,
        bank_account_id,
        user_id=current_user.id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


@router.delete("/bank-accounts/{bank_account_id}")
async def delete_company_bank_account(
    bank_account_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("delete")),
):
    existing = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await service.delete_company_bank_account(
        session,
        bank_account_id,
        user_id=current_user.id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


# ==============================================================================
# Master Ledger - Company Bank Accounts Category
# ==============================================================================

@router.get("/master-ledger/company-bank-accounts", response_model=List[schemas.CompanyBankAccountLedgerListItem])
async def list_company_bank_account_ledgers(
    office_id: Optional[int] = Query(None, description="Filter by issuing office"),
    bank_name: Optional[str] = Query(None, description="Filter by bank name"),
    account_type: Optional[str] = Query(None, description="Filter by account type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search bank, account number, office"),
    from_date: Optional[date] = Query(None, description="Start date of period"),
    to_date: Optional[date] = Query(None, description="End date of period"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None and scoped_office_id is not None and office_id != scoped_office_id:
        raise ForbiddenException("Access denied for requested issuing office.")
    effective_office_id = scoped_office_id if scoped_office_id is not None else office_id
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await master_ledger_service.list_company_bank_account_ledgers(
        session,
        office_id=effective_office_id,
        search=search,
        bank_name=bank_name,
        account_type=account_type,
        is_active=is_active,
        from_date=from_date,
        to_date=to_date,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


@router.get("/master-ledger/company-bank-accounts/{bank_account_id}", response_model=schemas.DetailedLedgerResponse)
async def get_company_bank_account_ledger_detail(
    bank_account_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search reference or particulars"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    ba = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(ba.issuing_office_id, current_office, current_user)
    is_admin = is_admin_user(current_user)
    user_office_ids = [oa.office_id for oa in current_user.office_assignments] if (hasattr(current_user, "office_assignments") and current_user.office_assignments) else None
    return await master_ledger_service.get_company_bank_account_ledger_detail(
        session,
        bank_account_id=bank_account_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )


# ==============================================================================
# Master Ledger - Company Vehicles Category (Fixed Assets / Tangible Fleet PPE)
# ==============================================================================

@router.get("/master-ledger/company-vehicles", response_model=List[schemas.CompanyVehicleLedgerListItem])
async def list_company_vehicle_ledgers(
    office_id: Optional[int] = Query(None, description="Filter by office"),
    vehicle_type: Optional[str] = Query(None, description="Filter by vehicle type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search vehicle number, chassis, engine"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None and scoped_office_id is not None and office_id != scoped_office_id:
        raise ForbiddenException("Access denied for requested issuing office.")
    effective_office_id = scoped_office_id if scoped_office_id is not None else office_id
    return await master_ledger_service.list_company_vehicle_ledgers(
        session,
        office_id=effective_office_id,
        search=search,
        vehicle_type=vehicle_type,
        is_active=is_active,
    )


@router.get("/master-ledger/company-vehicles/{vehicle_id}", response_model=schemas.DetailedLedgerResponse)
async def get_company_vehicle_ledger_detail(
    vehicle_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search reference or particulars"),
    tx_type: Optional[str] = Query(None, description="Filter by transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    veh = (await session.execute(select(CompanyVehicle).where(CompanyVehicle.id == vehicle_id))).scalar_one_or_none()
    if veh:
        ensure_record_office_access(veh.issuing_office_id, current_office, current_user)
    return await master_ledger_service.get_company_vehicle_ledger_detail(
        session,
        vehicle_id=vehicle_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
    )


# ==============================================================================
# Vehicle FASTag Ledgers Endpoints (Accounts -> Fastag Ledger & Master Ledger)
# ==============================================================================

@router.get("/fastag-ledgers", response_model=List[schemas.VehicleFastagLedgerListItem])
async def list_vehicle_fastag_ledgers_endpoint(
    office_id: Optional[int] = Query(None, description="Filter by office"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search ledger name, code, or vehicle number"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None and target_office_id is not None and office_id != target_office_id:
        raise ForbiddenException("Access denied for requested issuing office.")
    if target_office_id is None and office_id is not None:
        target_office_id = office_id
    return await master_ledger_service.list_vehicle_fastag_ledgers(
        session,
        office_id=target_office_id,
        search=search,
        is_active=is_active,
    )


@router.post("/fastag-ledgers", response_model=schemas.VehicleFastagLedgerListItem, status_code=status.HTTP_201_CREATED)
async def create_manual_fastag_ledger_endpoint(
    data: schemas.VehicleFastagLedgerCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    target_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    return await master_ledger_service.create_manual_fastag_ledger(session, data, office_id=target_office_id)


@router.put("/fastag-ledgers/{account_id}", response_model=schemas.VehicleFastagLedgerListItem)
async def update_manual_fastag_ledger_endpoint(
    account_id: int,
    data: schemas.VehicleFastagLedgerUpdate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("edit")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.update_manual_fastag_ledger(session, account_id, data, office_id=target_office_id)


@router.get("/fastag-ledgers/{account_id}", response_model=schemas.DetailedLedgerResponse)
async def get_vehicle_fastag_ledger_detail_endpoint(
    account_id: int,
    from_date: Optional[date] = Query(None, description="Start date of statement"),
    to_date: Optional[date] = Query(None, description="End date of statement"),
    search: Optional[str] = Query(None, description="Search reference or particulars"),
    tx_type: Optional[str] = Query(None, description="Filter by transaction type"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    target_office_id = resolve_office_scope(current_office, current_user)
    return await master_ledger_service.get_generic_account_ledger_detail(
        session,
        account_id=account_id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=target_office_id,
        include_unassigned=False,
    )



# ==============================================================================
# Journal Voucher Endpoints (TallyPrime-Style Accounting Adjustments)
# ==============================================================================

@router.get("/journal-vouchers/adjustment-types", response_model=List[schemas.JournalAdjustmentTypeInfo])
async def get_journal_adjustment_types_endpoint():
    """
    Returns the 14 standard Indian accounting adjustment categories with guidance metadata.
    """
    return service.get_journal_adjustment_types_list()


@router.post("/journal-vouchers/preview", response_model=schemas.JournalVoucherPreviewResponse)
async def preview_journal_voucher_endpoint(
    data: schemas.JournalVoucherCreate,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view", "journal_voucher")),
):
    """
    Dry-run preview of Journal Voucher entries, showing debit/credit balance,
    difference, and human-readable accounting impacts.
    """
    office_id = resolve_office_scope(current_office, current_user)
    return await service.preview_journal_voucher(session, data, office_id=office_id)


@router.get("/journal-vouchers", response_model=List[schemas.VoucherResponse])
async def list_journal_vouchers(
    office_id: Optional[int] = Query(None, description="Filter by issuing office"),
    adjustment_type: Optional[str] = Query(None, description="Filter by adjustment type"),
    from_date: Optional[date] = Query(None, description="Filter from date"),
    to_date: Optional[date] = Query(None, description="Filter to date"),
    status: Optional[str] = Query(None, description="Filter status: POSTED, DRAFT, VOID"),
    search: Optional[str] = Query(None, description="Search voucher number, reference, or narration"),
    session: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_accounts_permission("view", "journal_voucher")),
):
    """
    List Journal Vouchers with filtering by office, adjustment type, date range, and status.
    """
    scoped_office_id = resolve_office_scope(current_office, current_user)
    if office_id is not None and scoped_office_id is not None and office_id != scoped_office_id:
        raise ForbiddenException("Access denied for requested issuing office.")
    effective_office_id = scoped_office_id if scoped_office_id is not None else office_id

    vouchers = await service.get_vouchers(
        session,
        voucher_type=VoucherType.JOURNAL_VOUCHER.value,
        office_id=effective_office_id,
        include_unassigned=False,
    )

    filtered = []
    for v in vouchers:
        if adjustment_type and getattr(v, "note_category", None) != adjustment_type:
            continue
        if from_date and v.voucher_date < from_date:
            continue
        if to_date and v.voucher_date > to_date:
            continue
        if status:
            s_up = status.upper()
            if s_up == "VOID" and not v.is_void:
                continue
            elif s_up == "DRAFT" and (v.is_void or v.payment_status != "DRAFT"):
                continue
            elif s_up == "POSTED" and (v.is_void or v.payment_status == "DRAFT"):
                continue
        if search:
            q = search.lower().strip()
            match_num = q in (v.voucher_number or "").lower()
            match_ref = q in (v.reference_number or "").lower()
            match_narr = q in (v.narration or "").lower()
            match_party = q in (v.party_name or "").lower()
            if not (match_num or match_ref or match_narr or match_party):
                continue
        filtered.append(map_voucher_response(v))

    return filtered


@router.post("/journal-vouchers", response_model=schemas.VoucherResponse, status_code=status.HTTP_201_CREATED)
async def create_journal_voucher_endpoint(
    data: schemas.JournalVoucherCreate,
    session: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_accounts_permission("create", "journal_voucher")),
):
    """
    Create and post (or save as draft) a professional balanced Journal Voucher.
    """
    effective_office_id = resolve_write_office_id(current_office, getattr(data, "issuing_office_id", None), current_user)
    voucher = await service.create_journal_voucher(
        session,
        data,
        current_user=current_user,
        office_id=effective_office_id,
    )
    return map_voucher_response(voucher)


@router.put("/journal-vouchers/{voucher_id}", response_model=schemas.VoucherResponse)
async def update_journal_voucher_endpoint(
    voucher_id: int,
    data: schemas.JournalVoucherCreate,
    session: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_accounts_permission("edit", "journal_voucher")),
):
    """
    Update an existing Journal Voucher, updating its balanced debit/credit lines.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    effective_office_id = existing.issuing_office_id or resolve_office_scope(current_office, current_user)
    voucher = await service.update_journal_voucher(
        session,
        voucher_id=voucher_id,
        data=data,
        current_user=current_user,
        office_id=effective_office_id,
    )
    return map_voucher_response(voucher)


@router.post("/journal-vouchers/{voucher_id}/post", response_model=schemas.VoucherResponse)
async def post_draft_journal_voucher_endpoint(
    voucher_id: int,
    session: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_accounts_permission("create", "journal_voucher")),
):
    """
    Post a previously saved DRAFT Journal Voucher into the central Master Ledger.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    voucher = await service.post_draft_journal_voucher(session, voucher_id, current_user=current_user)
    return map_voucher_response(voucher)


@router.post("/journal-vouchers/{voucher_id}/reverse", response_model=schemas.VoucherResponse)
async def reverse_journal_voucher_endpoint(
    voucher_id: int,
    data: schemas.JournalVoucherReverseRequest,
    session: AsyncSession = Depends(get_tenant_db),
    current_office: Optional[Branch] = Depends(get_current_office),
    current_user: User = Depends(require_accounts_permission("create", "journal_voucher")),
):
    """
    Reverse an active Journal Voucher per TallyPrime rules, posting balanced reversing entries.
    """
    existing = await service.get_voucher_by_id(session, voucher_id)
    ensure_record_office_access(existing.issuing_office_id, current_office, current_user)
    voucher = await service.reverse_journal_voucher(session, voucher_id, data, current_user=current_user)
    return map_voucher_response(voucher)


# ==============================================================================
# Bank Statement Import & Reconciliation Endpoints (Auto BRS & Review Queue)
# ==============================================================================

def map_line_response(line: BankStatementLine) -> schemas.BankStatementLineResponse:
    return schemas.BankStatementLineResponse(
        id=line.id,
        import_id=line.import_id,
        row_number=line.row_number,
        transaction_id=line.transaction_id,
        value_date=line.value_date,
        txn_posted_date=line.txn_posted_date,
        cheque_number=line.cheque_number,
        description=line.description,
        cr_dr=line.cr_dr,
        amount=line.amount,
        available_balance=line.available_balance,
        status=line.status,
        skip_reason=line.skip_reason,
        ignore_reason=line.ignore_reason,
        ignored_by=line.ignored_by,
        ignored_at=line.ignored_at,
        suggested_party_type=line.suggested_party_type,
        suggested_party_id=line.suggested_party_id,
        suggested_party_name=line.suggested_party_name,
        suggested_ledger_account_id=line.suggested_ledger_account_id,
        confidence_score=line.confidence_score,
        suggested_voucher_type=line.suggested_voucher_type,
        suggested_payment_type=line.suggested_payment_type,
        question_prompt=line.question_prompt,
        question_options=line.question_options,
        question_answered=line.question_answered,
        question_answer=line.question_answer,
        bill_allocations_data=line.bill_allocations_data,
        matched_voucher_id=line.matched_voucher_id,
        matched_voucher_number=line.matched_voucher_number,
        created_voucher_id=line.created_voucher_id,
        created_voucher_number=line.created_voucher_number,
        created_at=line.created_at,
        updated_at=line.updated_at,
    )


def map_import_response(imp: BankStatementImport, include_lines: bool = True) -> schemas.BankStatementImportResponse:
    ba = imp.bank_account
    ac_num = ba.account_number if ba else ""
    masked = f"...{ac_num[-4:]}" if ac_num and len(ac_num) >= 4 else ac_num

    questions_waiting = 0
    lines_resp = None
    if include_lines and imp.lines:
        lines_resp = []
        for l in imp.lines:
            lines_resp.append(map_line_response(l))
            if l.status == "NEEDS_DECISION" and l.question_prompt and not l.question_answered:
                questions_waiting += 1
    elif imp.lines:
        for l in imp.lines:
            if l.status == "NEEDS_DECISION" and l.question_prompt and not l.question_answered:
                questions_waiting += 1

    return schemas.BankStatementImportResponse(
        id=imp.id,
        company_bank_account_id=imp.company_bank_account_id,
        bank_name=ba.bank_name if ba else None,
        account_number_masked=masked,
        account_number=ac_num,
        file_name=imp.file_name,
        file_hash=imp.file_hash,
        opening_balance=imp.opening_balance,
        closing_balance=imp.closing_balance,
        total_lines=imp.total_lines,
        money_out_count=imp.money_out_count,
        money_out_amount=imp.money_out_amount,
        money_in_count=imp.money_in_count,
        money_in_amount=imp.money_in_amount,
        matched_count=imp.matched_count,
        ready_count=imp.ready_count,
        needs_decision_count=imp.needs_decision_count,
        skipped_count=imp.skipped_count,
        vouchers_created_count=imp.vouchers_created_count,
        questions_waiting_count=questions_waiting,
        status=imp.status,
        void_reason=imp.void_reason,
        created_at=imp.created_at,
        lines=lines_resp,
    )


async def _ensure_bank_statement_line_access(
    session: AsyncSession, line_id: int, current_office: Optional[Branch], current_user: User
) -> None:
    from sqlalchemy.orm import selectinload
    line_rec = (await session.execute(
        select(BankStatementLine)
        .options(selectinload(BankStatementLine.import_session).selectinload(BankStatementImport.bank_account))
        .where(BankStatementLine.id == line_id)
    )).scalar_one_or_none()
    if line_rec:
        imp = line_rec.import_session
        rec_office = (
            getattr(line_rec, "issuing_office_id", None)
            or (getattr(imp, "issuing_office_id", None) if imp else None)
            or (imp.bank_account.issuing_office_id if imp and imp.bank_account else None)
        )
        ensure_record_office_access(rec_office, current_office, current_user)


@router.post("/bank-statements/import", response_model=schemas.BankStatementImportResponse, status_code=status.HTTP_201_CREATED)
async def import_bank_statement_file(
    bank_account_id: int = Form(...),
    file: UploadFile = File(...),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Upload and parse bank statement file into review queue.
    Validates company bank account match and duplicate file guard.
    """
    ba = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
    ensure_record_office_access(ba.issuing_office_id, current_office, current_user)
    content = await file.read()
    import_rec = await bank_statement_service.import_and_queue_bank_statement(
        session=session,
        bank_account_id=bank_account_id,
        file_bytes=content,
        file_name=file.filename or "statement.xls",
        current_user_id=current_user.id,
    )
    return map_import_response(import_rec, include_lines=True)


@router.get("/bank-statements/skipped-entries", response_model=List[schemas.SkippedEntriesReportItem])
async def get_skipped_entries_report_endpoint(
    bank_account_id: Optional[int] = Query(None, description="Optional bank account filter"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Retrieve full skipped entries audit report across all imports for this company/bank.
    """
    if bank_account_id is not None:
        ba = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
        ensure_record_office_access(ba.issuing_office_id, current_office, current_user)
    office_id = resolve_office_scope(current_office, current_user)
    return await bank_statement_service.get_skipped_entries_report(session, bank_account_id=bank_account_id, office_id=office_id)


@router.get("/bank-statements/{import_id}", response_model=schemas.BankStatementImportResponse)
async def get_bank_statement_import(
    import_id: int,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    Retrieve bank statement import review queue with all transaction lines.
    """
    from sqlalchemy.orm import selectinload
    q = (
        select(BankStatementImport)
        .options(
            selectinload(BankStatementImport.bank_account),
            selectinload(BankStatementImport.lines),
        )
        .where(BankStatementImport.id == import_id)
    )
    res = await session.execute(q)
    imp = res.scalar_one_or_none()
    if not imp:
        raise HTTPException(status_code=404, detail="Bank statement import not found.")
    imp_office_id = getattr(imp, "issuing_office_id", None) or (imp.bank_account.issuing_office_id if imp.bank_account else None)
    ensure_record_office_access(imp_office_id, current_office, current_user)
    return map_import_response(imp, include_lines=True)


@router.get("/bank-statements", response_model=List[schemas.BankStatementImportResponse])
async def list_bank_statement_imports(
    bank_account_id: Optional[int] = Query(None),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("view")),
):
    """
    List past bank statement imports.
    """
    from sqlalchemy.orm import selectinload
    if bank_account_id is not None:
        ba = await service.get_company_bank_account(session, bank_account_id, is_admin=True)
        ensure_record_office_access(ba.issuing_office_id, current_office, current_user)
    office_id = resolve_office_scope(current_office, current_user)
    q = (
        select(BankStatementImport)
        .join(CompanyBankAccount, BankStatementImport.company_bank_account_id == CompanyBankAccount.id)
        .options(
            selectinload(BankStatementImport.bank_account),
            selectinload(BankStatementImport.lines),
        )
        .order_by(BankStatementImport.created_at.desc())
    )
    if office_id is not None:
        q = q.where(CompanyBankAccount.issuing_office_id == office_id)
    if bank_account_id:
        q = q.where(BankStatementImport.company_bank_account_id == bank_account_id)
    res = await session.execute(q)
    imps = res.scalars().all()
    return [map_import_response(imp, include_lines=False) for imp in imps]


@router.post("/bank-statements/lines/{line_id}/resolve-question", response_model=schemas.BankStatementLineResponse)
async def resolve_line_question_endpoint(
    line_id: int,
    data: schemas.ResolveQuestionRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Answer interactive question on a Needs Decision line, updating party/rule and saving alias.
    """
    await _ensure_bank_statement_line_access(session, line_id, current_office, current_user)
    updated_line = await bank_statement_service.answer_line_question(
        session, line_id=line_id, data=data, current_user_id=current_user.id
    )
    return map_line_response(updated_line)


@router.post("/bank-statements/lines/{line_id}/confirm", response_model=schemas.VoucherResponse)
async def confirm_and_post_statement_line_endpoint(
    line_id: int,
    confirm_data: Optional[schemas.ConfirmLineRequest] = None,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Confirm and post a balanced double-entry voucher from a review queue line.
    Enforces locked bank account.
    """
    await _ensure_bank_statement_line_access(session, line_id, current_office, current_user)
    voucher = await bank_statement_service.confirm_and_post_line(
        session, line_id=line_id, confirm_data=confirm_data, current_user=current_user
    )
    return map_voucher_response(voucher)


@router.post("/bank-statements/{import_id}/bulk-confirm")
async def bulk_confirm_ready_lines_endpoint(
    import_id: int,
    data: Optional[schemas.BulkConfirmRequest] = None,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Bulk confirm all READY lines in import session. Never confirms Needs Decision lines.
    """
    from sqlalchemy.orm import selectinload
    imp = (await session.execute(
        select(BankStatementImport).options(selectinload(BankStatementImport.bank_account)).where(BankStatementImport.id == import_id)
    )).scalar_one_or_none()
    if imp:
        imp_office = getattr(imp, "issuing_office_id", None) or (imp.bank_account.issuing_office_id if imp.bank_account else None)
        ensure_record_office_access(imp_office, current_office, current_user)
    line_ids = data.line_ids if data else None
    return await bank_statement_service.bulk_confirm_ready_lines(
        session, import_id=import_id, line_ids=line_ids, current_user=current_user
    )


@router.post("/bank-statements/lines/{line_id}/ignore", response_model=schemas.BankStatementLineResponse)
async def ignore_statement_line_endpoint(
    line_id: int,
    data: schemas.IgnoreLineRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Mark a statement line as ignored permanently with reason (Hard Rule 0: never deleted).
    """
    await _ensure_bank_statement_line_access(session, line_id, current_office, current_user)
    user_name = getattr(current_user, "full_name", None) or getattr(current_user, "name", None) or current_user.email or f"User #{current_user.id}"
    line = await bank_statement_service.ignore_statement_line(
        session, line_id=line_id, reason=data.reason, user_name=user_name
    )
    return map_line_response(line)


@router.post("/bank-statements/lines/{line_id}/map-party", response_model=schemas.BankStatementLineResponse)
async def map_party_statement_line_endpoint(
    line_id: int,
    data: schemas.MapPartyRequest,
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("create")),
):
    """
    Map an unresolved or skipped statement line to a master party, save alias, and re-process.
    """
    await _ensure_bank_statement_line_access(session, line_id, current_office, current_user)
    line = await bank_statement_service.map_party_and_reprocess(
        session, line_id=line_id, data=data, current_user_id=current_user.id
    )
    return map_line_response(line)


@router.post("/bank-statements/{import_id}/void", response_model=schemas.BankStatementImportResponse)
async def void_bank_statement_import_endpoint(
    import_id: int,
    void_reason: str = Query(..., min_length=3, description="Reason for voiding import"),
    current_office: Optional[Branch] = Depends(get_current_office),
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_accounts_permission("edit")),
):
    """
    Void a bank statement import session (Hard Rule 0: never delete).
    """
    from datetime import datetime, timezone
    from sqlalchemy.orm import selectinload
    q = select(BankStatementImport).options(selectinload(BankStatementImport.bank_account)).where(BankStatementImport.id == import_id)
    imp = (await session.execute(q)).scalar_one_or_none()
    if not imp:
        raise HTTPException(status_code=404, detail="Bank statement import not found.")
    imp_office = getattr(imp, "issuing_office_id", None) or (imp.bank_account.issuing_office_id if imp.bank_account else None)
    ensure_record_office_access(imp_office, current_office, current_user)

    imp.status = "VOID"
    imp.void_reason = void_reason
    imp.voided_at = datetime.now(timezone.utc)
    imp.voided_by_id = current_user.id
    await session.commit()
    await session.refresh(imp)
    return map_import_response(imp, include_lines=False)


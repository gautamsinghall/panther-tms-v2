from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.tenant_db.session import get_tenant_db
from app.auth.dependencies import require_permission, get_current_office, resolve_office_scope, ensure_record_office_access
from app.tenant_db.models import User, Branch
from app.modules.einvoicing import schemas, service

router = APIRouter(
    prefix="/einvoicing",
    tags=["E-Invoicing"],
    dependencies=[Depends(require_permission("einvoicing", "general", "view"))],
)


def map_einvoice_response(rec) -> schemas.EInvoiceResponse:
    resp = schemas.EInvoiceResponse.model_validate(rec)
    resp.ack_no = rec.ack_number
    if rec.voucher:
        resp.voucher_number = rec.voucher.voucher_number
        resp.party_name = rec.voucher.party_name
        resp.net_amount = rec.voucher.net_amount
    return resp


@router.post("/generate-irn", response_model=schemas.EInvoiceResponse, status_code=status.HTTP_201_CREATED)
async def generate_irn(
    data: schemas.GenerateIRNRequest,
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_permission("einvoicing", "generate_irn", "create")),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    office_id = resolve_office_scope(current_office, current_user)
    record = await service.generate_irn_for_voucher(session, data, office_id=office_id)
    return map_einvoice_response(record)


@router.get("/irn-list", response_model=List[schemas.EInvoiceResponse])
async def list_irns(
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_permission("einvoicing", "irn_list", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    office_id = resolve_office_scope(current_office, current_user)
    records = await service.get_irn_list(session, office_id=office_id)
    return [map_einvoice_response(r) for r in records]


@router.post("/cancel-irn", response_model=schemas.EInvoiceResponse)
async def cancel_irn(
    data: schemas.CancelIRNRequest,
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_permission("einvoicing", "cancel_irn", "edit")),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    existing = await service.get_einvoice_by_irn(session, data.irn)
    rec_office_id = existing.issuing_office_id or (existing.voucher.issuing_office_id if existing.voucher else None)
    ensure_record_office_access(rec_office_id, current_office, current_user)
    record = await service.cancel_irn(session, data)
    return map_einvoice_response(record)


@router.get("/irn/{irn}", response_model=schemas.EInvoiceResponse)
async def get_einvoice(
    irn: str,
    session: AsyncSession = Depends(get_tenant_db),
    current_user: User = Depends(require_permission("einvoicing", "irn_list", "view")),
    current_office: Optional[Branch] = Depends(get_current_office),
):
    record = await service.get_einvoice_by_irn(session, irn)
    rec_office_id = record.issuing_office_id or (record.voucher.issuing_office_id if record.voucher else None)
    ensure_record_office_access(rec_office_id, current_office, current_user)
    return map_einvoice_response(record)


@router.get("/taxpayer/{gstin}", response_model=schemas.TaxpayerDetailsResponse)
async def get_taxpayer_details(
    gstin: str,
    _perm: bool = Depends(require_permission("einvoicing", "taxpayer", "view")),
):
    data = await service.get_taxpayer_details(gstin)
    return schemas.TaxpayerDetailsResponse(**data)

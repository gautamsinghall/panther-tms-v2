import re
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, desc, text
from sqlalchemy.orm import raiseload, selectinload
from fastapi import HTTPException, status

from app.tenant_db.models import (
    BillingClient,
    Vendor,
    Driver,
    Account,
    Voucher,
    VoucherType,
    LedgerEntry,
    HireChallan,
    TripAdvance,
    TripExpense,
    LR,
    Branch,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    CompanyBankAccount,
    CompanyVehicle,
    VehicleOwner,
    EmployeeMaster,
)
from app.core.fy import derive_financial_year
from app.modules.accounts import schemas
from app.modules.statements.opening_balance_service import (
    get_fy_opening_snapshot,
    resolve_account_opening_tuple,
)


# ------------------------------------------------------------------------------
# Helpers: Account auto-linking and resolution
# ------------------------------------------------------------------------------

VEHICLE_FASTAG_LEDGER_TYPE = "VEHICLE_FASTAG_LEDGER"


async def ensure_fastag_ledger_hierarchy(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> Tuple[int, Optional[int]]:
    """
    Resolve (or create if missing) the Indian accounting hierarchy for Vehicle FASTag Ledgers
    from the Misc masters: Assets (ASSET) -> Current Assets (CA) -> Vehicle FASTag Wallets (CA_FASTAG_WALLET).
    """
    pg_stmt = select(PrimaryGroup).where(or_(PrimaryGroup.code == "ASSET", PrimaryGroup.name.ilike("Assets")))
    if office_id is not None:
        pg_stmt = pg_stmt.where(PrimaryGroup.issuing_office_id == office_id)
    pg = (await session.execute(pg_stmt)).scalars().first()
    if not pg:
        pg = PrimaryGroup(
            issuing_office_id=office_id,
            code="ASSET",
            name="Assets",
            nature="DEBIT",
            description="Economic resources, properties, vehicles, bank & cash balances owned by the business",
        )
        session.add(pg)
        await session.flush()

    grp_stmt = select(GroupInPrimary).where(
        or_(GroupInPrimary.code == "CA", GroupInPrimary.name.ilike("%Current Asset%"))
    )
    if office_id is not None:
        grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == office_id)
    grp = (await session.execute(grp_stmt)).scalars().first()
    if not grp:
        grp = GroupInPrimary(
            issuing_office_id=office_id,
            primary_group_id=pg.id,
            code="CA",
            name="Current Assets",
            description="Short-term operating assets: Prepaid taxes, prepaid insurance, wallets, and operating advances",
        )
        session.add(grp)
        await session.flush()

    subgrp_stmt = select(SubgroupInGroup).where(
        SubgroupInGroup.group_id == grp.id,
        or_(SubgroupInGroup.code == "CA_FASTAG_WALLET", SubgroupInGroup.name.ilike("%FASTag%")),
    )
    if office_id is not None:
        subgrp_stmt = subgrp_stmt.where(SubgroupInGroup.issuing_office_id == office_id)
    subgrp = (await session.execute(subgrp_stmt)).scalars().first()
    if not subgrp:
        subgrp = SubgroupInGroup(
            issuing_office_id=office_id,
            group_id=grp.id,
            code="CA_FASTAG_WALLET",
            name="Vehicle FASTag Wallets",
            description="Prepaid NHAI FASTag toll wallet balances linked to commercial fleet vehicles",
        )
        session.add(subgrp)
        await session.flush()

    return grp.id, subgrp.id

async def get_or_create_party_account(
    session: AsyncSession,
    party_type: str,
    party_id: int,
    party_name: str,
    party_code: Optional[str] = None,
    office_id: Optional[int] = None,
) -> Account:
    """
    Ensure every Billing Client, Vendor, Driver, Vehicle, and Employee has a dedicated Account
    properly bound to its issuing office and Primary Group / Group / Subgroup.
    """
    account: Optional[Account] = None
    eff_office_id = office_id

    if party_type == "BILLING_CLIENT":
        if eff_office_id is None:
            bc_obj = await session.get(BillingClient, party_id)
            if bc_obj:
                eff_office_id = bc_obj.issuing_office_id
        stmt = select(Account).where(
            or_(
                Account.billing_client_id == party_id,
                Account.code == f"BC_{party_id}",
                Account.name == party_name,
            )
        )
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        res = await session.execute(stmt)
        account = res.scalars().first()

        # Find Sundry Debtors group
        grp_stmt = select(GroupInPrimary).where(
            or_(GroupInPrimary.code == "DEBTORS", GroupInPrimary.name.ilike("%Debtor%"))
        )
        if eff_office_id is not None:
            grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "DEBTORS"))).scalars().first()
        group_id = grp.id if grp else 1

        # Find Corporate Debtors subgroup under DEBTORS
        subgrp_stmt = select(SubgroupInGroup).where(
            SubgroupInGroup.group_id == group_id,
            or_(SubgroupInGroup.code == "DEBTORS_CORP", SubgroupInGroup.name.ilike("%Corporate%"))
        )
        subgrp = (await session.execute(subgrp_stmt)).scalars().first()
        if not subgrp:
            subgrp = (await session.execute(select(SubgroupInGroup).where(SubgroupInGroup.group_id == group_id))).scalars().first()
        subgroup_id = subgrp.id if subgrp else None

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=party_name,
                code=party_code or f"BC_{party_id:04d}",
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                billing_client_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if eff_office_id is not None and account.issuing_office_id != eff_office_id:
                account.issuing_office_id = eff_office_id
                updated = True
            if not account.billing_client_id:
                account.billing_client_id = party_id
                updated = True
            if account.group_id != group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and account.subgroup_id != subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if updated:
                await session.flush()

    elif party_type == "VENDOR":
        if eff_office_id is None:
            vend_obj = await session.get(Vendor, party_id)
            if vend_obj:
                eff_office_id = vend_obj.issuing_office_id
        stmt = select(Account).options(raiseload("*")).where(
            or_(
                Account.vendor_id == party_id,
                Account.code == f"VEND_{party_id}",
                Account.name == party_name,
            )
        )
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        res = await session.execute(stmt)
        account = res.scalars().first()

        # Find Sundry Creditors group
        grp_stmt = select(GroupInPrimary).where(
            or_(GroupInPrimary.code == "CREDITORS", GroupInPrimary.name.ilike("%Creditor%"))
        )
        if eff_office_id is not None:
            grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "CREDITORS"))).scalars().first()
        group_id = grp.id if grp else 1

        # Find Market Vehicle / General Creditors subgroup
        subgrp_stmt = select(SubgroupInGroup).where(
            SubgroupInGroup.group_id == group_id,
            or_(SubgroupInGroup.code == "CRED_MARKET_VEHICLES", SubgroupInGroup.name.ilike("%Market Vehicle%"))
        )
        if eff_office_id is not None:
            subgrp_stmt = subgrp_stmt.where(SubgroupInGroup.issuing_office_id == eff_office_id)
        subgrp = (await session.execute(subgrp_stmt)).scalars().first()
        if not subgrp:
            sub_fb = select(SubgroupInGroup).where(SubgroupInGroup.group_id == group_id)
            if eff_office_id is not None:
                sub_fb = sub_fb.where(SubgroupInGroup.issuing_office_id == eff_office_id)
            subgrp = (await session.execute(sub_fb)).scalars().first()
        subgroup_id = subgrp.id if subgrp else None

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=party_name,
                code=party_code or f"VEND_{party_id:04d}",
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="CR",
                vendor_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if eff_office_id is not None and account.issuing_office_id != eff_office_id and (
                account.issuing_office_id is None or account.vendor_id == party_id
            ):
                account.issuing_office_id = eff_office_id
                updated = True
            if not account.vendor_id:
                account.vendor_id = party_id
                updated = True
            if account.group_id != group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and account.subgroup_id != subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if updated:
                await session.flush()

    elif party_type == "DRIVER":
        if eff_office_id is None:
            drv_obj = await session.get(Driver, party_id)
            if drv_obj:
                eff_office_id = drv_obj.issuing_office_id

        stmt = (
            select(Account)
            .options(raiseload("*"))
            .where(
                or_(
                    Account.driver_id == party_id,
                    Account.code == f"DRV_{party_id}",
                    Account.code == f"DRV_{party_id:04d}",
                    Account.code == f"DRV-{party_id:04d}",
                    Account.name == party_name,
                    Account.name == f"Driver - {party_name}",
                )
            )
        )
        if eff_office_id is not None:
            account = (
                await session.execute(stmt.where(Account.issuing_office_id == eff_office_id))
            ).scalars().first()
        else:
            account = (await session.execute(stmt)).scalars().first()

        # Driver Trip Advances belong under LOANS_ADV_ASSET (Loans & Advances Asset)
        grp_stmt = select(GroupInPrimary).where(GroupInPrimary.code == "LOANS_ADV_ASSET")
        if eff_office_id is not None:
            grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "LOANS_ADV_ASSET"))).scalars().first()
        if not grp:
            grp_stmt = select(GroupInPrimary).where(
                or_(GroupInPrimary.name.ilike("%Loans & Advances%"), GroupInPrimary.code == "CA")
            )
            if eff_office_id is not None:
                grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
            grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp:
            grp = (
                await session.execute(
                    select(GroupInPrimary).where(
                        or_(GroupInPrimary.name.ilike("%Loans & Advances%"), GroupInPrimary.code == "CA")
                    )
                )
            ).scalars().first()
        group_id = grp.id if grp else 1

        # Find Driver Trip Advances subgroup
        subgrp_stmt = select(SubgroupInGroup).where(
            SubgroupInGroup.group_id == group_id,
            or_(SubgroupInGroup.code == "ADV_DRIVER_TRIP", SubgroupInGroup.name.ilike("%Driver%")),
        )
        subgrp = (await session.execute(subgrp_stmt)).scalars().first()
        if not subgrp:
            subgrp = (await session.execute(select(SubgroupInGroup).where(SubgroupInGroup.group_id == group_id))).scalars().first()
        subgroup_id = subgrp.id if subgrp else None

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=f"Driver - {party_name}",
                code=party_code or f"DRV_{party_id:04d}",
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                driver_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if eff_office_id is not None and account.issuing_office_id != eff_office_id and (
                account.issuing_office_id is None or account.driver_id == party_id
            ):
                account.issuing_office_id = eff_office_id
                updated = True
            if not account.driver_id:
                account.driver_id = party_id
                updated = True
            if account.group_id != group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and account.subgroup_id != subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if not account.opening_balance_type:
                account.opening_balance_type = "DR"
                updated = True
            if updated:
                await session.flush()

    elif party_type == "COMPANY_VEHICLE":
        if eff_office_id is None:
            v_obj = await session.get(CompanyVehicle, party_id)
            if v_obj:
                eff_office_id = v_obj.issuing_office_id
        clean_v_name = party_name if party_name.startswith("Vehicle - ") else f"Vehicle - {party_name}"
        raw_reg = party_name.replace("Vehicle - ", "").strip()
        code_val = party_code or f"VEH_{party_id:04d}"

        stmt = select(Account).where(
            or_(
                Account.company_vehicle_id == party_id,
                Account.code == code_val,
                Account.code == f"VEH_{party_id}",
                Account.name == clean_v_name,
                Account.name == raw_reg,
            )
        )
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        res = await session.execute(stmt)
        account = res.scalars().first()

        # Fixed Assets group (FA) under ASSET (Assets - Nature: DEBIT)
        grp_stmt = select(GroupInPrimary).where(
            or_(GroupInPrimary.code == "FA", GroupInPrimary.name.ilike("%Fixed Asset%"))
        )
        if eff_office_id is not None:
            grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "FA"))).scalars().first()
        group_id = grp.id if grp else 1

        # Subgroup under FA (Company Owned Fleet Vehicles / Heavy Commercial Vehicles)
        subgrp_stmt = select(SubgroupInGroup).where(
            SubgroupInGroup.group_id == group_id,
            or_(
                SubgroupInGroup.code == "FA_COMPANY_VEHICLES",
                SubgroupInGroup.code == "FA_HEAVY_VEHICLES",
                SubgroupInGroup.name.ilike("%Company%Vehicle%"),
                SubgroupInGroup.name.ilike("%Commercial%Vehicle%"),
            )
        )
        subgrp = (await session.execute(subgrp_stmt)).scalars().first()
        if not subgrp:
            subgrp = (await session.execute(select(SubgroupInGroup).where(SubgroupInGroup.group_id == group_id))).scalars().first()
        subgroup_id = subgrp.id if subgrp else None

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=clean_v_name,
                code=code_val,
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                company_vehicle_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if eff_office_id is not None and account.issuing_office_id is None:
                account.issuing_office_id = eff_office_id
                updated = True
            if hasattr(account, "company_vehicle_id") and not account.company_vehicle_id:
                account.company_vehicle_id = party_id
                updated = True
            if account.group_id != group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and account.subgroup_id != subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if not account.opening_balance_type:
                account.opening_balance_type = "DR"
                updated = True
            if updated:
                await session.flush()

        # Ensure CompanyVehicle master has account_id bound
        veh = await session.get(CompanyVehicle, party_id)
        if veh and hasattr(veh, "account_id") and veh.account_id != account.id:
            veh.account_id = account.id
            await session.flush()

    elif party_type == "VEHICLE_LOAN":
        clean_name = f"Vehicle Loan - {party_name}" if not party_name.startswith("Vehicle Loan - ") else party_name
        code_val = party_code or f"VLOAN_{party_id:04d}"
        grp_q = select(GroupInPrimary).where(GroupInPrimary.code == "SECURED_LOANS")
        if eff_office_id is not None:
            grp_q = grp_q.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_q.limit(1))).scalar_one_or_none()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "SECURED_LOANS").limit(1))).scalar_one_or_none()
        if not grp:
            return None  # Minimal test fixture without SECURED_LOANS
        sub_q = select(SubgroupInGroup).where(SubgroupInGroup.group_id == grp.id)
        subgrp = (await session.execute(sub_q.limit(1))).scalar_one_or_none()
        stmt = select(Account).where(Account.code == code_val)
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        account = (await session.execute(stmt.limit(1))).scalar_one_or_none()
        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=clean_name,
                code=code_val,
                group_id=grp.id,
                subgroup_id=subgrp.id if subgrp else None,
                opening_balance=Decimal("0.00"),
                opening_balance_type="CR",
                ledger_type="VEHICLE_LOAN",
                is_active=True,
            )
            session.add(account)
            await session.flush()
        elif account.name != clean_name:
            account.name = clean_name
            await session.flush()

    elif party_type == "VEHICLE_ACCUM_DEP":
        clean_name = f"Accumulated Dep. - {party_name}" if not party_name.startswith("Accumulated Dep.") else party_name
        code_val = party_code or f"VDEP_{party_id:04d}"
        grp_q = select(GroupInPrimary).where(GroupInPrimary.code == "FA")
        if eff_office_id is not None:
            grp_q = grp_q.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_q.limit(1))).scalar_one_or_none()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "FA").limit(1))).scalar_one_or_none()
        if not grp:
            return None
        sub_q = select(SubgroupInGroup).where(SubgroupInGroup.group_id == grp.id)
        subgrp = (await session.execute(sub_q.limit(1))).scalar_one_or_none()
        stmt = select(Account).where(Account.code == code_val)
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        account = (await session.execute(stmt.limit(1))).scalar_one_or_none()
        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=clean_name,
                code=code_val,
                group_id=grp.id,
                subgroup_id=subgrp.id if subgrp else None,
                opening_balance=Decimal("0.00"),
                opening_balance_type="CR",
                ledger_type="VEHICLE_ACCUM_DEP",
                is_active=True,
            )
            session.add(account)
            await session.flush()
        elif account.name != clean_name:
            account.name = clean_name
            await session.flush()

    elif party_type in ("STAFF_IMPREST", "EMPLOYEE_IMPREST", "EMPLOYEE"):
        if eff_office_id is None:
            emp_obj = await session.get(EmployeeMaster, party_id)
            if emp_obj:
                eff_office_id = emp_obj.issuing_office_id
        clean_name = party_name if party_name.startswith("Imprest - ") else f"Imprest - {party_name}"
        raw_name = party_name.replace("Imprest - ", "").strip()
        code_val = party_code or f"EMP_IMP_{party_id:04d}"

        stmt = select(Account).where(
            or_(
                Account.employee_id == party_id,
                Account.code == code_val,
                Account.code == f"EMP_IMP_{party_id}",
                Account.name == clean_name,
                Account.name == raw_name,
            )
        )
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        res = await session.execute(stmt)
        account = res.scalars().first()

        # Find Group in Primary: Current Assets (CA) or Loans & Advances (LOANS_ADV_ASSET)
        grp_stmt = select(GroupInPrimary).where(
            or_(
                GroupInPrimary.code == "CA",
                GroupInPrimary.code == "LOANS_ADV_ASSET",
                GroupInPrimary.name.ilike("%Current Asset%"),
                GroupInPrimary.name.ilike("%Loans & Advances%"),
            )
        )
        if eff_office_id is not None:
            grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == eff_office_id)
        grp = (await session.execute(grp_stmt)).scalars().first()
        if not grp and eff_office_id is not None:
            grp = (await session.execute(select(GroupInPrimary).where(GroupInPrimary.code == "CA"))).scalars().first()
        group_id = grp.id if grp else 1

        # Find or create Subgroup in Group: Staff Imprest & Operating Float (CA_STAFF_IMPREST)
        subgrp_stmt = select(SubgroupInGroup).where(
            or_(
                SubgroupInGroup.code == "CA_STAFF_IMPREST",
                SubgroupInGroup.name.ilike("%Staff Imprest%"),
                SubgroupInGroup.name.ilike("%Operating Float%"),
            )
        )
        if eff_office_id is not None:
            subgrp_stmt = subgrp_stmt.where(SubgroupInGroup.issuing_office_id == eff_office_id)
        subgrp = (await session.execute(subgrp_stmt)).scalars().first()
        if not subgrp:
            subgrp = SubgroupInGroup(
                issuing_office_id=eff_office_id,
                name="Staff Imprest & Operating Float",
                code="CA_STAFF_IMPREST",
                group_id=group_id,
            )
            session.add(subgrp)
            await session.flush()
        subgroup_id = subgrp.id if subgrp else None

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=clean_name,
                code=code_val,
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                employee_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if eff_office_id is not None and account.issuing_office_id is None:
                account.issuing_office_id = eff_office_id
                updated = True
            if not account.employee_id:
                account.employee_id = party_id
                updated = True
            if account.group_id != group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and account.subgroup_id != subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if not account.opening_balance_type:
                account.opening_balance_type = "DR"
                updated = True
            if updated:
                await session.flush()

        # Ensure EmployeeMaster has imprest_account_id bound
        emp = await session.get(EmployeeMaster, party_id)
        if emp and hasattr(emp, "imprest_account_id") and emp.imprest_account_id != account.id:
            emp.imprest_account_id = account.id
            await session.flush()

    elif party_type == "VEHICLE_FASTAG":
        if eff_office_id is None:
            veh_obj = await session.get(CompanyVehicle, party_id)
            if veh_obj:
                eff_office_id = veh_obj.issuing_office_id
        raw_reg = party_name.replace("Fastag ", "").replace("FASTag ", "").strip()
        clean_ft_name = f"Fastag {raw_reg}"
        code_val = party_code or f"FTAG_{party_id:04d}"

        stmt = select(Account).where(
            or_(
                Account.fastag_vehicle_id == party_id,
                Account.code == code_val,
                Account.code == f"FTAG_{party_id}",
                func.lower(Account.name) == clean_ft_name.lower(),
            ),
            Account.company_vehicle_id.is_(None),
            Account.billing_client_id.is_(None),
            Account.vendor_id.is_(None),
            Account.driver_id.is_(None),
        )
        if eff_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == eff_office_id)
        account = (await session.execute(stmt)).scalars().first()
        group_id, subgroup_id = await ensure_fastag_ledger_hierarchy(session, office_id=eff_office_id)

        if not account:
            account = Account(
                issuing_office_id=eff_office_id,
                name=clean_ft_name,
                code=code_val,
                group_id=group_id,
                subgroup_id=subgroup_id,
                opening_balance=Decimal("0.00"),
                opening_balance_type="DR",
                ledger_type=VEHICLE_FASTAG_LEDGER_TYPE,
                fastag_vehicle_id=party_id,
                is_active=True,
            )
            session.add(account)
            await session.flush()
        else:
            updated = False
            if account.name != clean_ft_name:
                account.name = clean_ft_name
                updated = True
            if account.fastag_vehicle_id != party_id:
                account.fastag_vehicle_id = party_id
                updated = True
            if eff_office_id is not None and account.issuing_office_id is None:
                account.issuing_office_id = eff_office_id
                updated = True
            if account.ledger_type != VEHICLE_FASTAG_LEDGER_TYPE:
                account.ledger_type = VEHICLE_FASTAG_LEDGER_TYPE
                updated = True
            if not account.group_id:
                account.group_id = group_id
                updated = True
            if subgroup_id and not account.subgroup_id:
                account.subgroup_id = subgroup_id
                updated = True
            if updated:
                await session.flush()

    if account and getattr(account, "id", None):
        rel_res = await session.execute(
            select(Account)
            .options(
                selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
                selectinload(Account.subgroup),
            )
            .where(Account.id == account.id)
        )
        account = rel_res.scalar_one_or_none() or account

    return account


# ------------------------------------------------------------------------------
# 1. Master Ledger Overview Summary
# ------------------------------------------------------------------------------

async def get_master_ledger_summary(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.MasterLedgerOverviewResponse:
    """
    Overview metrics for the 3 categories:
    1. Billing Clients (Receivables)
    2. Vendors (Payables)
    3. Drivers (Imprest / Advances & Settlements)
    """
    # 1. Billing Clients Summary
    bc_list = await list_billing_client_ledgers(session, office_id=office_id, include_unassigned=include_unassigned)
    bc_total_accounts = len(bc_list)
    bc_total_debit = sum(item.total_debit for item in bc_list)
    bc_total_credit = sum(item.total_credit for item in bc_list)
    bc_total_outstanding = sum(item.outstanding_balance for item in bc_list if item.balance_type == "DR")
    bc_settled = sum(1 for item in bc_list if item.balance_type == "NIL" or item.outstanding_balance == Decimal("0.00"))
    bc_pending = bc_total_accounts - bc_settled

    # 2. Vendors Summary
    vend_list = await list_vendor_ledgers(session, office_id=office_id, include_unassigned=include_unassigned)
    vend_total_accounts = len(vend_list)
    vend_total_debit = sum(item.total_debit for item in vend_list)
    vend_total_credit = sum(item.total_credit for item in vend_list)
    vend_total_outstanding = sum(item.outstanding_payable for item in vend_list if item.balance_type == "CR")
    vend_settled = sum(1 for item in vend_list if item.balance_type == "NIL" or item.outstanding_payable == Decimal("0.00"))
    vend_pending = vend_total_accounts - vend_settled

    # 3. Drivers Summary
    drv_list = await list_driver_ledgers(session, office_id=office_id, include_unassigned=include_unassigned)
    drv_total_accounts = len(drv_list)
    drv_total_advances = sum(item.total_advances for item in drv_list)
    drv_total_expenses = sum(item.total_expenses for item in drv_list)
    drv_net_balance = sum(item.current_balance for item in drv_list if item.balance_type == "DR") - sum(item.current_balance for item in drv_list if item.balance_type == "CR")
    drv_settled = sum(1 for item in drv_list if item.balance_type == "NIL" or item.current_balance == Decimal("0.00"))
    drv_pending = drv_total_accounts - drv_settled

    # 4. Company Vehicles (Fixed Assets / Tangible Fleet PPE) Summary
    veh_list = await list_company_vehicle_ledgers(session, office_id=office_id)
    veh_total_accounts = len(veh_list)
    veh_total_debit = sum(item.total_debit for item in veh_list)
    veh_total_credit = sum(item.total_credit for item in veh_list)
    veh_book_value = sum(item.current_balance for item in veh_list if item.balance_type == "DR")
    veh_active = sum(1 for item in veh_list if item.is_active)
    veh_inactive = veh_total_accounts - veh_active

    # 5. Company Bank Accounts Summary
    bank_list = await list_company_bank_account_ledgers(session, office_id=office_id)
    bank_total_accounts = len(bank_list)
    bank_total_debit = sum(item.total_debit for item in bank_list)
    bank_total_credit = sum(item.total_credit for item in bank_list)
    bank_net_balance = sum(item.current_balance for item in bank_list if item.balance_type == "DR") - sum(item.current_balance for item in bank_list if item.balance_type == "CR")
    bank_active = sum(1 for item in bank_list if item.is_active)
    bank_inactive = bank_total_accounts - bank_active

    # 5b. Cash Accounts Summary (Cash-in-hand / Petty Cash, separate from Bank Accounts)
    cash_list = await list_cash_account_ledgers(session, office_id=office_id)
    cash_total_accounts = len(cash_list)
    cash_total_debit = sum(item.total_debit for item in cash_list)
    cash_total_credit = sum(item.total_credit for item in cash_list)
    cash_net_balance = sum(item.current_balance for item in cash_list if item.balance_type == "DR") - sum(item.current_balance for item in cash_list if item.balance_type == "CR")
    cash_active = sum(1 for item in cash_list if item.is_active)
    cash_inactive = cash_total_accounts - cash_active

    # 6. Duties & Taxes (Statutory GST / TDS) Summary
    tax_list = await list_duties_and_taxes_ledgers(session, office_id=office_id)
    tax_total_accounts = len(tax_list)
    tax_total_debit = sum(item.total_debit for item in tax_list)
    tax_total_credit = sum(item.total_credit for item in tax_list)
    tax_net_payable = sum(item.current_balance for item in tax_list if item.balance_type == "CR")
    tax_settled = sum(1 for item in tax_list if item.balance_type == "NIL" or item.current_balance == Decimal("0.00"))
    tax_pending = tax_total_accounts - tax_settled

    # 7. Staff Imprest Summary
    staff_imp_list = await list_staff_imprest_ledgers(session, office_id=office_id, include_unassigned=include_unassigned)
    si_total_accounts = len(staff_imp_list)
    si_total_advances = sum(item.total_advances for item in staff_imp_list)
    si_total_expenses = sum(item.total_expenses for item in staff_imp_list)
    si_net_balance = sum(item.current_balance for item in staff_imp_list if item.balance_type == "DR") - sum(item.current_balance for item in staff_imp_list if item.balance_type == "CR")
    si_settled = sum(1 for item in staff_imp_list if item.balance_type == "NIL" or item.current_balance == Decimal("0.00"))
    si_pending = si_total_accounts - si_settled

    # 8. Vehicle FASTag Ledgers Summary
    ft_list = await list_vehicle_fastag_ledgers(session, office_id=office_id)
    ft_total_accounts = len(ft_list)
    ft_total_debit = sum(item.total_debit for item in ft_list)
    ft_total_credit = sum(item.total_credit for item in ft_list)
    ft_net_balance = sum(item.current_balance for item in ft_list if item.balance_type == "DR") - sum(item.current_balance for item in ft_list if item.balance_type == "CR")
    ft_settled = sum(1 for item in ft_list if item.is_active)
    ft_pending = ft_total_accounts - ft_settled

    # 8. Live Hierarchy Counts (Ind AS / Tally 3-tier)
    pg_q = select(func.count(PrimaryGroup.id))
    g_q = select(func.count(GroupInPrimary.id))
    sg_q = select(func.count(SubgroupInGroup.id))
    if office_id is not None:
        pg_q = pg_q.where(PrimaryGroup.issuing_office_id == office_id)
        g_q = g_q.where(GroupInPrimary.issuing_office_id == office_id)
        sg_q = sg_q.where(SubgroupInGroup.issuing_office_id == office_id)
    pg_count = (await session.execute(pg_q)).scalar() or 0
    g_count = (await session.execute(g_q)).scalar() or 0
    sg_count = (await session.execute(sg_q)).scalar() or 0

    if pg_count == 0 or g_count == 0 or sg_count == 0:
        from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
        seed_res = await seed_indian_accounting_chart_of_accounts(session, office_id=office_id)
        pg_count = seed_res.get("total_primary_groups", pg_count)
        g_count = seed_res.get("total_groups", g_count)
        sg_count = seed_res.get("total_subgroups", sg_count)

    return schemas.MasterLedgerOverviewResponse(
        billing_clients=schemas.CategoryOverviewStat(
            total_accounts=bc_total_accounts,
            total_outstanding=bc_total_outstanding,
            total_debit=bc_total_debit,
            total_credit=bc_total_credit,
            settled_count=bc_settled,
            pending_count=bc_pending,
        ),
        vendors=schemas.CategoryOverviewStat(
            total_accounts=vend_total_accounts,
            total_outstanding=vend_total_outstanding,
            total_debit=vend_total_debit,
            total_credit=vend_total_credit,
            settled_count=vend_settled,
            pending_count=vend_pending,
        ),
        drivers=schemas.CategoryOverviewStat(
            total_accounts=drv_total_accounts,
            total_outstanding=drv_net_balance if drv_net_balance > Decimal("0.00") else Decimal("0.00"),
            total_debit=drv_total_advances,
            total_credit=drv_total_expenses,
            settled_count=drv_settled,
            pending_count=drv_pending,
        ),
        company_vehicles=schemas.CategoryOverviewStat(
            total_accounts=veh_total_accounts,
            total_outstanding=veh_book_value,
            total_debit=veh_total_debit,
            total_credit=veh_total_credit,
            settled_count=veh_active,
            pending_count=veh_inactive,
        ),
        company_bank_accounts=schemas.CategoryOverviewStat(
            total_accounts=bank_total_accounts,
            total_outstanding=bank_net_balance,
            total_debit=bank_total_debit,
            total_credit=bank_total_credit,
            settled_count=bank_active,
            pending_count=bank_inactive,
        ),
        cash_accounts=schemas.CategoryOverviewStat(
            total_accounts=cash_total_accounts,
            total_outstanding=cash_net_balance,
            total_debit=cash_total_debit,
            total_credit=cash_total_credit,
            settled_count=cash_active,
            pending_count=cash_inactive,
        ),
        duties_and_taxes=schemas.CategoryOverviewStat(
            total_accounts=tax_total_accounts,
            total_outstanding=tax_net_payable,
            total_debit=tax_total_debit,
            total_credit=tax_total_credit,
            settled_count=tax_settled,
            pending_count=tax_pending,
        ),
        staff_imprest=schemas.CategoryOverviewStat(
            total_accounts=si_total_accounts,
            total_outstanding=si_net_balance,
            total_debit=si_total_advances,
            total_credit=si_total_expenses,
            settled_count=si_settled,
            pending_count=si_pending,
        ),
        vehicle_fastag_ledgers=schemas.CategoryOverviewStat(
            total_accounts=ft_total_accounts,
            total_outstanding=ft_net_balance,
            total_debit=ft_total_debit,
            total_credit=ft_total_credit,
            settled_count=ft_settled,
            pending_count=ft_pending,
        ),
        hierarchy=schemas.HierarchyOverviewStat(
            primary_groups_count=pg_count,
            groups_count=g_count,
            subgroups_count=sg_count,
            status="100% Compliant" if (pg_count >= 5 and g_count >= 25 and sg_count >= 63) else "Compliant",
        ),
    )


# ------------------------------------------------------------------------------
# 5. Duties & Taxes (Statutory GST, TDS, TCS) Ledgers
# ------------------------------------------------------------------------------

async def list_duties_and_taxes_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
) -> List[schemas.DutiesAndTaxesLedgerListItem]:
    """
    Fetch all statutory tax and duties ledgers (GST Output/Input/RCM, TDS u/s 194C/194J/194Q, TCS)
    bound under Duties & Taxes (TAX) and Current Assets (CA - TDS Receivable).
    Calculates live debits, credits, and current balances across all voucher postings.
    """
    if office_id is not None or (await session.execute(select(Account.id).limit(1))).scalar_one_or_none() is None:
        from app.modules.accounts.service import ensure_standard_accounts
        await ensure_standard_accounts(session, office_id=office_id)

    stmt = (
        select(Account)
        .options(
            raiseload("*"),
            selectinload(Account.group).options(
                raiseload("*"),
                selectinload(GroupInPrimary.primary_group).options(raiseload("*")),
            ),
            selectinload(Account.subgroup).options(raiseload("*")),
        )
        .join(Account.group)
        .where(
            or_(
                GroupInPrimary.code == "TAX",
                Account.code.like("ACC_GST_%"),
                Account.code.like("ACC_TDS_%"),
                Account.code.like("ACC_TCS_%"),
                Account.code == "ACC_STATUTORY_DUES",
            )
        )
        .order_by(Account.code.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    accounts = list((await session.execute(stmt)).scalars().all())

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(session, None, office_id=office_id)

    tax_acc_ids = [a.id for a in accounts]
    tx_map: Dict[int, Tuple[Decimal, Decimal, int, Any]] = {}
    if tax_acc_ids:
        tx_batch_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
                func.max(LedgerEntry.entry_date),
            )
            .join(LedgerEntry.voucher)
            .where(
                LedgerEntry.account_id.in_(tax_acc_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
            .group_by(LedgerEntry.account_id)
        )
        if office_id:
            tx_batch_q = tx_batch_q.where(Voucher.issuing_office_id == office_id)
        if has_carried and fy_start:
            tx_batch_q = tx_batch_q.where(LedgerEntry.entry_date >= fy_start)
        tx_map = {
            r[0]: (Decimal(str(r[1] or "0.00")), Decimal(str(r[2] or "0.00")), int(r[3] or 0), r[4])
            for r in (await session.execute(tx_batch_q)).all()
        }

    items: List[schemas.DutiesAndTaxesLedgerListItem] = []
    for acc in accounts:
        open_bal, open_type = resolve_account_opening_tuple(acc, ob_map, has_carried)

        tot_dr, tot_cr, tx_count, max_date = tx_map.get(acc.id, (Decimal("0.00"), Decimal("0.00"), 0, None))

        if open_type == "CR":
            net_balance = open_bal + tot_cr - tot_dr
            if net_balance > Decimal("0.00"):
                bal_type = "CR"
                cur_bal = net_balance
            elif net_balance < Decimal("0.00"):
                bal_type = "DR"
                cur_bal = abs(net_balance)
            else:
                bal_type = "NIL"
                cur_bal = Decimal("0.00")
        else:
            net_balance = open_bal + tot_dr - tot_cr
            if net_balance > Decimal("0.00"):
                bal_type = "DR"
                cur_bal = net_balance
            elif net_balance < Decimal("0.00"):
                bal_type = "CR"
                cur_bal = abs(net_balance)
            else:
                bal_type = "NIL"
                cur_bal = Decimal("0.00")

        upper_code = acc.code.upper()
        upper_name = acc.name.upper()
        if "GST" in upper_code or "GST" in upper_name:
            t_type = "GST"
        elif "TDS" in upper_code or "TDS" in upper_name:
            t_type = "TDS"
        elif "TCS" in upper_code or "TCS" in upper_name:
            t_type = "TCS"
        else:
            t_type = "STATUTORY"

        grp = acc.group
        subgrp = acc.subgroup
        pg = grp.primary_group if grp else None

        item = schemas.DutiesAndTaxesLedgerListItem(
            id=acc.id,
            name=acc.name,
            code=acc.code,
            primary_group_name=pg.name if pg else "Liabilities",
            primary_group_code=pg.code if pg else "LIABILITY",
            group_name=grp.name if grp else "Duties & Taxes",
            group_code=grp.code if grp else "TAX",
            subgroup_name=subgrp.name if subgrp else ("GST Duties" if t_type == "GST" else "TDS Withholdings"),
            subgroup_code=subgrp.code if subgrp else None,
            opening_balance=open_bal,
            opening_balance_type=open_type,
            total_debit=tot_dr,
            total_credit=tot_cr,
            current_balance=cur_bal,
            balance_type=bal_type,
            last_transaction_date=max_date,
            transaction_count=tx_count or 0,
            tax_type=t_type,
        )
        items.append(item)

    if search:
        st = search.strip().lower()
        items = [
            it for it in items
            if st in it.name.lower() or st in it.code.lower() or (it.subgroup_name and st in it.subgroup_name.lower())
        ]

    return items


# ------------------------------------------------------------------------------
# 6. Universal Ledger Statement (For Any Ledger in Chart of Accounts)
# ------------------------------------------------------------------------------

async def get_generic_account_ledger_detail(
    session: AsyncSession,
    account_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.DetailedLedgerResponse:
    """
    Universal chronological ledger statement for ANY ledger account in the chart of accounts,
    including all Duties & Taxes ledgers, Bank, Cash, Expenses, Revenue, and Party accounts.
    Calculates prior opening balance, running balances, particulars, voucher references, and double-entry postings.
    """
    stmt = (
        select(Account)
        .options(
            selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
            selectinload(Account.subgroup),
            selectinload(Account.company_bank_account).selectinload(CompanyBankAccount.issuing_office),
            selectinload(Account.billing_client).selectinload(BillingClient.issuing_office),
            selectinload(Account.vendor),
            selectinload(Account.driver),
        )
        .where(Account.id == account_id)
    )
    acc = (await session.execute(stmt)).scalar_one_or_none()
    if not acc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Account #{account_id} not found")
    if office_id is not None and acc.issuing_office_id != office_id:
        if not (include_unassigned and acc.issuing_office_id is None):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: account belongs to another issuing office.")

    from app.core.fy import derive_financial_year
    from app.modules.statements.opening_balance_service import get_fy_opening_snapshot, resolve_account_opening_tuple

    _, _, g_has_carried, g_fy_start, g_ob_map = await get_fy_opening_snapshot(
        session, financial_year=derive_financial_year(from_date or to_date or date.today()), office_id=office_id
    )
    grp = acc.group
    subgrp = acc.subgroup
    pg = grp.primary_group if grp else None

    init_open, init_open_type = resolve_account_opening_tuple(
        acc, g_ob_map, g_has_carried, office_id=acc.issuing_office_id
    )
    if not init_open_type:
        init_open_type = "CR" if (pg and pg.nature == "CREDIT") else "DR"

    init_dr = init_open if init_open_type == "DR" else Decimal("0.00")
    init_cr = init_open if init_open_type == "CR" else Decimal("0.00")

    if from_date and (not g_has_carried or not g_fy_start or from_date > g_fy_start):
        prior_stmt = (
            select(
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .join(LedgerEntry.voucher)
            .where(
                LedgerEntry.account_id == acc.id,
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
                LedgerEntry.entry_date < from_date,
            )
        )
        if g_has_carried and g_fy_start:
            prior_stmt = prior_stmt.where(LedgerEntry.entry_date >= g_fy_start)
        if office_id:
            prior_stmt = prior_stmt.where(Voucher.issuing_office_id == office_id)
        p_dr, p_cr = (await session.execute(prior_stmt)).one()
        eff_dr = init_dr + Decimal(str(p_dr or "0.00"))
        eff_cr = init_cr + Decimal(str(p_cr or "0.00"))
    else:
        eff_dr = init_dr
        eff_cr = init_cr

    is_credit_nature = ((pg.nature or "").strip().upper() == "CREDIT") if pg else (init_open_type == "CR")

    if is_credit_nature:
        net_prior = eff_cr - eff_dr
        if net_prior >= Decimal("0.00"):
            opening_balance = net_prior
            opening_balance_type = "CR"
        else:
            opening_balance = abs(net_prior)
            opening_balance_type = "DR"
    else:
        net_prior = eff_dr - eff_cr
        if net_prior >= Decimal("0.00"):
            opening_balance = net_prior
            opening_balance_type = "DR"
        else:
            opening_balance = abs(net_prior)
            opening_balance_type = "CR"

    tx_stmt = (
        select(LedgerEntry)
        .options(
            selectinload(LedgerEntry.voucher).selectinload(Voucher.issuing_office),
            selectinload(LedgerEntry.voucher).selectinload(Voucher.lr),
        )
        .join(LedgerEntry.voucher)
        .where(
            LedgerEntry.account_id == acc.id,
            LedgerEntry.is_reversal == False,
            Voucher.is_void == False,
        )
    )
    g_eff_from = max(from_date, g_fy_start) if (g_has_carried and g_fy_start and from_date) else (g_fy_start if (g_has_carried and g_fy_start) else from_date)
    if g_eff_from:
        tx_stmt = tx_stmt.where(LedgerEntry.entry_date >= g_eff_from)
    if to_date:
        tx_stmt = tx_stmt.where(LedgerEntry.entry_date <= to_date)
    if office_id:
        tx_stmt = tx_stmt.where(Voucher.issuing_office_id == office_id)

    tx_stmt = tx_stmt.order_by(LedgerEntry.entry_date.asc(), LedgerEntry.id.asc())
    entries = (await session.execute(tx_stmt)).scalars().all()

    current_running = (opening_balance if opening_balance_type == "CR" else -opening_balance) if is_credit_nature else (opening_balance if opening_balance_type == "DR" else -opening_balance)
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    transactions: List[schemas.LedgerTransaction] = []

    for entry in entries:
        v = entry.voucher
        if v and v.is_void:
            continue
        if tx_type and tx_type.upper() != "ALL":
            if v and v.voucher_type.upper() != tx_type.upper():
                continue

        dr = Decimal(str(entry.debit_amount or "0.00"))
        cr = Decimal(str(entry.credit_amount or "0.00"))
        total_debit += dr
        total_credit += cr

        if is_credit_nature:
            current_running += (cr - dr)
            bal_type = "CR" if current_running >= Decimal("0.00") else "DR"
        else:
            current_running += (dr - cr)
            bal_type = "DR" if current_running >= Decimal("0.00") else "CR"

        part = entry.narration
        if not part and v:
            part = v.narration or (f"{v.party_name} - {v.voucher_type.replace('_', ' ').title()}" if v.party_name else f"{v.voucher_type.replace('_', ' ').title()} - {v.voucher_number}")
        if not part:
            part = acc.name

        v_num = v.voucher_number if v else f"TX-{entry.id}"
        v_type = v.voucher_type if v else "JOURNAL_VOUCHER"
        ref_no = v.reference_number if v else None
        v_id = v.id if v else entry.voucher_id

        transactions.append(
            schemas.LedgerTransaction(
                id=entry.id,
                entry_date=entry.entry_date,
                voucher_id=v_id,
                voucher_number=v_num,
                voucher_type=v_type,
                reference_number=ref_no,
                particulars=part,
                debit_amount=dr,
                credit_amount=cr,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status="CLEARED",
            )
        )

    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    if is_credit_nature:
        if current_running >= Decimal("0.00"):
            closing_balance = current_running
            closing_balance_type = "CR"
        else:
            closing_balance = abs(current_running)
            closing_balance_type = "DR"
    else:
        if current_running >= Decimal("0.00"):
            closing_balance = current_running
            closing_balance_type = "DR"
        else:
            closing_balance = abs(current_running)
            closing_balance_type = "CR"

    if getattr(acc, "ledger_type", None) == VEHICLE_FASTAG_LEDGER_TYPE or getattr(acc, "fastag_vehicle_id", None):
        cat_name = "VEHICLE_FASTAG"
    elif grp and grp.code == "TAX":
        cat_name = "DUTIES_AND_TAXES"
    elif acc.billing_client_id:
        cat_name = "BILLING_CLIENT"
    elif acc.vendor_id:
        cat_name = "VENDOR"
    elif acc.driver_id:
        cat_name = "DRIVER"
    elif acc.company_bank_account:
        cat_name = "COMPANY_BANK_ACCOUNT"
    else:
        cat_name = "GENERAL_LEDGER"

    party_details = schemas.PartyDetails(
        id=acc.id,
        name=acc.name,
        code=acc.code,
        vehicle_number=acc.fastag_vehicle.vehicle_number if getattr(acc, "fastag_vehicle", None) else None,
        group_name=grp.name if grp else None,
        subgroup_name=subgrp.name if subgrp else None,
        primary_group_name=pg.name if pg else None,
        account_type=grp.name if grp else "General Ledger",
    )

    return schemas.DetailedLedgerResponse(
        category=cat_name,
        party=party_details,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 7. Verification & Hierarchy Healing
# ------------------------------------------------------------------------------

async def verify_and_heal_chart_of_accounts(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> schemas.HierarchyVerificationResponse:
    """
    Explicitly verifies and binds all master ledgers to their Primary Groups,
    Groups in Primary, and Subgroups in Group per Indian Accounting Standards / Tally Prime.
    Auto-seeds all standard Duties & Taxes (GST, TDS, TCS) and core operational ledgers.
    """
    from app.modules.misc.tally_chart_of_accounts import seed_indian_accounting_chart_of_accounts
    result = await seed_indian_accounting_chart_of_accounts(session, office_id=office_id)
    return schemas.HierarchyVerificationResponse(
        status=result["status"],
        primary_groups_seeded=result["primary_groups_seeded"],
        groups_seeded=result["groups_seeded"],
        subgroups_seeded=result["subgroups_seeded"],
        core_accounts_seeded=result["core_accounts_seeded"],
        accounts_healed=result["accounts_healed"],
        total_primary_groups=result["total_primary_groups"],
        total_groups=result["total_groups"],
        total_subgroups=result["total_subgroups"],
        message="Master ledger hierarchy verified and bound to Indian Accounting Standards & Tally Prime successfully.",
    )


# ------------------------------------------------------------------------------
# 2. Billing Client Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def list_billing_client_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    search: Optional[str] = None,
) -> List[schemas.BillingClientLedgerListItem]:
    """
    Fetch all Billing Clients from Billing Client Master and compute
    their opening balance, total debits, total credits, and outstanding receivables.
    """
    stmt = (
        select(BillingClient)
        .options(selectinload(BillingClient.issuing_office))
        .where(or_(BillingClient.is_active == True, BillingClient.is_active.is_(None)))
        .order_by(BillingClient.name.asc())
    )

    if office_id:
        stmt = stmt.where(BillingClient.issuing_office_id == office_id)

    if search:
        s_term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                BillingClient.name.ilike(s_term),
                BillingClient.code.ilike(s_term),
                BillingClient.company_name.ilike(s_term),
                BillingClient.phone.ilike(s_term),
                BillingClient.gstin.ilike(s_term),
            )
        )

    res = await session.execute(stmt)
    clients = list(res.scalars().all())

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(session, None, office_id=office_id)

    # Fetch vouchers with scalar fields only and outerjoin LR for quick aggregation
    v_stmt = (
        select(
            Voucher.id,
            Voucher.billing_client_id,
            Voucher.party_name,
            Voucher.voucher_type,
            Voucher.net_amount,
            Voucher.voucher_date,
            LR.billing_customer_id,
        )
        .outerjoin(LR, Voucher.lr_id == LR.id)
        .where(Voucher.is_void == False)
    )
    if office_id:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)

    v_res = await session.execute(v_stmt)
    v_rows = v_res.all()

    # Pre-index into dictionaries for O(1) matching per client
    v_by_client_id = defaultdict(list)
    v_by_lr_client_id = defaultdict(list)
    v_by_party_name = defaultdict(list)
    for r in v_rows:
        vid, v_bc_id, v_pname, v_type, v_amt, v_date, lr_bc_id = r
        v_item = {
            "id": vid,
            "type": v_type,
            "amount": Decimal(str(v_amt or "0.00")),
            "date": v_date,
        }
        if v_bc_id:
            v_by_client_id[v_bc_id].append(v_item)
        if lr_bc_id:
            v_by_lr_client_id[lr_bc_id].append(v_item)
        if v_pname:
            v_by_party_name[v_pname.strip().lower()].append(v_item)

    # Fetch all accounts linked to billing clients
    acc_stmt = select(Account).where(Account.billing_client_id.is_not(None))
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_res = await session.execute(acc_stmt)
    acc_map = {acc.billing_client_id: acc for acc in acc_res.scalars().all()}

    # Group vouchers by client using O(1) pre-indexed dictionaries
    items: List[schemas.BillingClientLedgerListItem] = []
    for client in clients:
        c_acc = acc_map.get(client.id)
        open_bal, open_type = resolve_account_opening_tuple(c_acc, ob_map, has_carried) if c_acc else (Decimal("0.00"), "DR")

        # Match vouchers via indexed lookups
        seen_vids = set()
        c_vouchers = []
        for v in v_by_client_id.get(client.id, []):
            if v["id"] not in seen_vids:
                seen_vids.add(v["id"])
                c_vouchers.append(v)
        for v in v_by_lr_client_id.get(client.id, []):
            if v["id"] not in seen_vids:
                seen_vids.add(v["id"])
                c_vouchers.append(v)
        if client.name:
            for v in v_by_party_name.get(client.name.strip().lower(), []):
                if v["id"] not in seen_vids:
                    seen_vids.add(v["id"])
                    c_vouchers.append(v)
        if client.company_name:
            for v in v_by_party_name.get(client.company_name.strip().lower(), []):
                if v["id"] not in seen_vids:
                    seen_vids.add(v["id"])
                    c_vouchers.append(v)

        total_debit = Decimal("0.00")
        total_credit = Decimal("0.00")
        last_date: Optional[date] = None

        for v in c_vouchers:
            v_amt = v["amount"]
            v_date = v["date"]
            if not last_date or (v_date and v_date > last_date):
                last_date = v_date

            # Invoice, Debit Note = Debit (+DR to Client receivable)
            if v["type"] in [
                VoucherType.TRANSPORT_INVOICE.value,
                VoucherType.GENERAL_INVOICE.value,
                VoucherType.DEBIT_NOTE.value,
            ]:
                total_debit += v_amt
            # Receipt, Credit Note = Credit (+CR from Client)
            elif v["type"] in [
                VoucherType.RECEIPT_VOUCHER.value,
                VoucherType.CREDIT_NOTE.value,
            ]:
                total_credit += v_amt

        # Opening balance effect
        net_opening = open_bal if open_type == "DR" else -open_bal
        net_outstanding = net_opening + total_debit - total_credit

        if net_outstanding > Decimal("0.00"):
            bal_type = "DR"
            outstanding_abs = net_outstanding
        elif net_outstanding < Decimal("0.00"):
            bal_type = "CR"
            outstanding_abs = abs(net_outstanding)
        else:
            bal_type = "NIL"
            outstanding_abs = Decimal("0.00")

        items.append(
            schemas.BillingClientLedgerListItem(
                id=client.id,
                name=client.name,
                code=client.code or f"BC-{client.id:04d}",
                company_name=client.company_name,
                contact_person=client.contact_person,
                phone=client.phone,
                email=client.email,
                gstin=client.gstin,
                pan=client.pan,
                opening_balance=open_bal,
                opening_balance_type=open_type,
                total_debit=total_debit,
                total_credit=total_credit,
                outstanding_balance=outstanding_abs,
                balance_type=bal_type,
                last_transaction_date=last_date,
                transaction_count=len(c_vouchers),
                issuing_office_id=client.issuing_office_id,
                issuing_office_name=client.issuing_office.name if client.issuing_office else None,
            )
        )

    return items


async def get_billing_client_ledger_detail(
    session: AsyncSession,
    client_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.DetailedLedgerResponse:
    """
    Get complete chronological financial statement for a specific billing client.
    Includes date range filters, search, voucher type filter, running balance,
    and link back to original document.
    """
    stmt = (
        select(BillingClient)
        .options(selectinload(BillingClient.issuing_office))
        .where(BillingClient.id == client_id)
    )
    res = await session.execute(stmt)
    client = res.scalar_one_or_none()
    if not client:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Billing Client #{client_id} not found")
    if office_id is not None and client.issuing_office_id != office_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Billing client belongs to another issuing office.")

    # Auto-link or fetch dedicated Account
    account = await get_or_create_party_account(
        session, "BILLING_CLIENT", client.id, client.name, client.code, office_id=client.issuing_office_id or office_id
    )

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(
        session, derive_financial_year(from_date or to_date), office_id=account.issuing_office_id or office_id
    )
    initial_bal, _init_t = resolve_account_opening_tuple(account, ob_map, has_carried)
    initial_dr = initial_bal if _init_t == "DR" else Decimal("0.00")
    initial_cr = initial_bal if _init_t == "CR" else Decimal("0.00")

    # Fetch all vouchers relevant to client
    v_stmt = (
        select(Voucher)
        .options(
            selectinload(Voucher.lr),
            selectinload(Voucher.hire_challan),
            selectinload(Voucher.issuing_office),
            selectinload(Voucher.ledger_entries),
        )
        .where(
            or_(
                Voucher.billing_client_id == client.id,
                Voucher.account_id == account.id,
                Voucher.party_name.ilike(client.name),
                Voucher.party_name.ilike(client.company_name or client.name),
            )
        )
    )
    if office_id:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)

    v_res = await session.execute(v_stmt)
    all_vouchers = list(v_res.scalars().all())

    # Calculate prior opening balance if from_date is supplied
    prior_dr = Decimal("0.00")
    prior_cr = Decimal("0.00")

    if from_date:
        for v in all_vouchers:
            if not v.is_void and v.voucher_date and v.voucher_date < from_date:
                amt = Decimal(str(v.net_amount or "0.00"))
                if v.voucher_type in [VoucherType.TRANSPORT_INVOICE.value, VoucherType.GENERAL_INVOICE.value, VoucherType.DEBIT_NOTE.value]:
                    prior_dr += amt
                elif v.voucher_type in [VoucherType.RECEIPT_VOUCHER.value, VoucherType.CREDIT_NOTE.value]:
                    prior_cr += amt

    eff_dr = initial_dr + prior_dr
    eff_cr = initial_cr + prior_cr
    if eff_dr >= eff_cr:
        opening_balance = eff_dr - eff_cr
        opening_balance_type = "DR"
    else:
        opening_balance = eff_cr - eff_dr
        opening_balance_type = "CR"

    # Filter period vouchers
    period_vouchers = []
    for v in all_vouchers:
        if from_date and v.voucher_date and v.voucher_date < from_date:
            continue
        if to_date and v.voucher_date and v.voucher_date > to_date:
            continue
        if tx_type and tx_type.upper() != "ALL":
            if v.voucher_type.upper() != tx_type.upper():
                continue
        period_vouchers.append(v)

    # Sort chronologically
    period_vouchers.sort(key=lambda x: (x.voucher_date or date.min, x.id))

    # Compute running balance
    transactions: List[schemas.LedgerTransaction] = []
    current_running = (opening_balance if opening_balance_type == "DR" else -opening_balance)
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")

    for v in period_vouchers:
        amt = Decimal(str(v.net_amount or "0.00"))
        is_void = v.is_void

        dr_amt = Decimal("0.00")
        cr_amt = Decimal("0.00")

        if v.voucher_type in [
            VoucherType.TRANSPORT_INVOICE.value,
            VoucherType.GENERAL_INVOICE.value,
            VoucherType.DEBIT_NOTE.value,
        ]:
            dr_amt = amt
        elif v.voucher_type in [
            VoucherType.RECEIPT_VOUCHER.value,
            VoucherType.CREDIT_NOTE.value,
        ]:
            cr_amt = amt
        else:
            dr_amt = amt

        if is_void:
            v_status = "VOIDED"
            # Voided vouchers don't alter running balance
        else:
            v_status = "POSTED"
            current_running += (dr_amt - cr_amt)
            total_debit += dr_amt
            total_credit += cr_amt

        # Format reference & particulars
        ref_no = v.reference_number
        if not ref_no and v.lr:
            ref_no = f"LR {v.lr.lr_number}"
        particulars = v.narration or f"{v.voucher_type.replace('_', ' ').title()} - {v.voucher_number}"

        bal_type = "DR" if current_running >= Decimal("0.00") else "CR"

        transactions.append(
            schemas.LedgerTransaction(
                id=v.id,
                entry_date=v.voucher_date,
                voucher_id=v.id,
                voucher_number=v.voucher_number,
                voucher_type=v.voucher_type,
                reference_number=ref_no,
                particulars=particulars,
                debit_amount=dr_amt,
                credit_amount=cr_amt,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status=v_status,
                is_void=is_void,
                is_reversal=False,
                source_type="LR" if v.lr_id else "VOUCHER",
                source_id=v.lr_id or v.id,
            )
        )

    # Search filter within transactions
    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    # Closing Balance
    if current_running >= Decimal("0.00"):
        closing_balance = current_running
        closing_balance_type = "DR"
    else:
        closing_balance = abs(current_running)
        closing_balance_type = "CR"

    party_details = schemas.PartyDetails(
        id=client.id,
        name=client.name,
        code=client.code or f"BC-{client.id:04d}",
        company_name=client.company_name,
        contact_person=client.contact_person,
        phone=client.phone,
        email=client.email,
        gstin=client.gstin,
        pan=client.pan,
        address=client.address,
        city=client.city,
        state=client.state,
        pincode=client.pincode,
        credit_period_days=client.credit_period_days,
        credit_limit=client.credit_limit,
        payment_terms=client.payment_terms,
        issuing_office_name=client.issuing_office.name if client.issuing_office else None,
    )

    return schemas.DetailedLedgerResponse(
        category="BILLING_CLIENT",
        party=party_details,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 3. Vendor Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def ensure_unified_creditor_vendors(session: AsyncSession, office_id: Optional[int] = None) -> None:
    """
    Ensures every trade creditor account under Sundry Creditors (CREDITORS)
    and every Vehicle Owner registered in transport operations has a matching
    and synchronized Vendor master entry in general_vendors within the same issuing office.
    """
    # shortcut: creditor sync runs on query access rather than a background event stream, upgrade to CDC/event listener when write volume exceeds 500 tx/s
    grp_stmt = select(GroupInPrimary.id).where(
        or_(
            GroupInPrimary.code == "CREDITORS",
            GroupInPrimary.name.ilike("%Creditor%"),
        )
    )
    if office_id is not None:
        grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == office_id)
    cred_grp_res = await session.execute(grp_stmt)
    cred_grp_ids = list(cred_grp_res.scalars().all())

    acc_conditions = [Account.vehicle_owner_id.isnot(None)]
    if cred_grp_ids:
        acc_conditions.append(Account.group_id.in_(cred_grp_ids))

    acc_stmt = select(Account).where(
        or_(*acc_conditions),
        Account.code != "ACC_SUNDRY_CREDITORS",
        Account.is_active == True,
    )
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    accs = list((await session.execute(acc_stmt)).scalars().all())

    v_stmt = select(Vendor)
    if office_id is not None:
        v_stmt = v_stmt.where(Vendor.issuing_office_id == office_id)
    all_vendors = list((await session.execute(v_stmt)).scalars().all())
    vendor_by_id = {v.id: v for v in all_vendors}
    vendor_by_key = {(v.issuing_office_id, v.name.strip().lower()): v for v in all_vendors if v.name}
    vendor_by_name = {v.name.strip().lower(): v for v in all_vendors if v.name}
    vendor_by_pan = {(v.issuing_office_id, v.pan.strip().upper()): v for v in all_vendors if v.pan}

    vo_stmt = select(VehicleOwner).where(VehicleOwner.is_active == True)
    if office_id is not None:
        vo_stmt = vo_stmt.where(VehicleOwner.issuing_office_id == office_id)
    all_owners = list((await session.execute(vo_stmt)).scalars().all())
    owner_by_id = {vo.id: vo for vo in all_owners}
    owner_by_key = {(vo.issuing_office_id, vo.name.strip().lower()): vo for vo in all_owners if vo.name}

    modified = False

    # 1. Sync accounts to vendors within same office
    for acc in accs:
        acc_oid = acc.issuing_office_id if acc.issuing_office_id is not None else office_id
        v = vendor_by_id.get(acc.vendor_id) if acc.vendor_id else None
        if not v and acc.name:
            v = vendor_by_key.get((acc_oid, acc.name.strip().lower()))
        if not v and acc.name:
            vo = owner_by_id.get(acc.vehicle_owner_id) if acc.vehicle_owner_id else owner_by_key.get((acc_oid, acc.name.strip().lower()))
            v = Vendor(
                issuing_office_id=acc_oid,
                name=acc.name,
                pan=(vo.pan if vo else None),
                phone=(vo.phone if vo else None),
                state=(vo.state if vo else None),
                city=(vo.city if vo else None),
                address=(vo.address if vo else None),
                industry="Transporter / Fleet Owner" if (acc.vehicle_owner_id or (acc.code and "TRP" in acc.code.upper())) else "Creditor / Supplier",
                account_status="Active",
                is_active=True,
            )
            session.add(v)
            await session.flush()
            vendor_by_id[v.id] = v
            vendor_by_key[(v.issuing_office_id, v.name.strip().lower())] = v
            if v.pan:
                vendor_by_pan[(v.issuing_office_id, v.pan.strip().upper())] = v
            modified = True

        if v:
            if acc.vendor_id != v.id:
                acc.vendor_id = v.id
                modified = True
            if not acc.vehicle_owner_id and acc.name and (acc_oid, acc.name.strip().lower()) in owner_by_key:
                acc.vehicle_owner_id = owner_by_key[(acc_oid, acc.name.strip().lower())].id
                modified = True

    # 2. Sync vehicle owners to vendors and creditor accounts within same office
    for vo in all_owners:
        vo_oid = vo.issuing_office_id if vo.issuing_office_id is not None else office_id
        v = vendor_by_key.get((vo_oid, vo.name.strip().lower()))
        if not v and vo.pan:
            v = vendor_by_pan.get((vo_oid, vo.pan.strip().upper()))
        if not v:
            v = Vendor(
                issuing_office_id=vo_oid,
                name=vo.name,
                pan=vo.pan,
                phone=vo.phone,
                state=vo.state,
                city=vo.city,
                address=vo.address,
                industry="Transporter / Fleet Owner",
                account_status="Active",
                is_active=True,
            )
            session.add(v)
            await session.flush()
            vendor_by_id[v.id] = v
            vendor_by_key[(v.issuing_office_id, v.name.strip().lower())] = v
            if v.pan:
                vendor_by_pan[(v.issuing_office_id, v.pan.strip().upper())] = v
            modified = True

        v_acc = await get_or_create_party_account(session, "VENDOR", v.id, v.name, v.pan, office_id=vo_oid)
        if not v_acc.vehicle_owner_id or v_acc.vehicle_owner_id != vo.id:
            v_acc.vehicle_owner_id = vo.id
            modified = True

    # 3. Link vouchers missing vendor_id (strictly same office)
    if vendor_by_key or vendor_by_id:
        acc_ids = [a.id for a in accs]
        v_upd_stmt = select(Voucher).where(
            Voucher.vendor_id.is_(None),
            Voucher.is_void == False,
        )
        if office_id is not None:
            v_upd_stmt = v_upd_stmt.where(Voucher.issuing_office_id == office_id)
        unlinked_vouchers = list((await session.execute(v_upd_stmt)).scalars().all())
        for uv in unlinked_vouchers:
            matched_v = None
            uv_oid = uv.issuing_office_id if uv.issuing_office_id is not None else office_id
            if uv.party_name and (uv_oid, uv.party_name.strip().lower()) in vendor_by_key:
                matched_v = vendor_by_key[(uv_oid, uv.party_name.strip().lower())]
            elif uv.account_id in acc_ids:
                for a in accs:
                    if a.id == uv.account_id and a.vendor_id:
                        matched_v = vendor_by_id.get(a.vendor_id)
                        break
            if matched_v:
                uv.vendor_id = matched_v.id
                modified = True

    if modified:
        await session.flush()


def _extract_vendor_voucher_tds(v: Voucher) -> Tuple[Decimal, str]:
    """Return (tds_amount, tds_section) for a vendor booking or payment voucher."""
    if v.voucher_type == VoucherType.HIRE_CHALLAN.value:
        return Decimal(str(v.tax_amount or "0.00")), "194C"
    tb = v.tax_breakup if isinstance(v.tax_breakup, dict) else {}
    return Decimal(str(tb.get("tds_amount") or "0.00")), str(tb.get("tds_section") or "194C")


async def list_vendor_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    search: Optional[str] = None,
) -> List[schemas.VendorLedgerListItem]:
    """
    Fetch all Vendors from Vendor Master and compute their opening balance,
    total payables/credits (Purchases & confirmed Hire Challans), total debits (Payments),
    and outstanding payable balance.
    """
    db_name = getattr(getattr(session.get_bind(), "url", None), "database", None) or "default"
    if db_name == ":memory:":
        await ensure_unified_creditor_vendors(session, office_id=office_id)
    else:
        from app.core.cache import cache_get, cache_set, get_tenant_cache_version
        ver = await get_tenant_cache_version(db_name)
        sync_key = f"panther:{db_name}:v{ver}:vendor_sync:{office_id or 'all'}"
        if not await cache_get(sync_key):
            await ensure_unified_creditor_vendors(session, office_id=office_id)
            await cache_set(sync_key, True, ttl_seconds=300)

    stmt = (
        select(Vendor)
        .options(selectinload(Vendor.issuing_office))
        .where(or_(Vendor.is_active == True, Vendor.is_active.is_(None)))
        .order_by(Vendor.name.asc())
    )

    if office_id:
        stmt = stmt.where(Vendor.issuing_office_id == office_id)

    if search:
        s_term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Vendor.name.ilike(s_term),
                Vendor.phone.ilike(s_term),
                Vendor.gstin.ilike(s_term),
                Vendor.pan.ilike(s_term),
            )
        )

    res = await session.execute(stmt)
    vendors = list(res.scalars().all())

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(session, None, office_id=office_id)

    # Map accounts
    acc_stmt = select(Account).where(Account.vendor_id.is_not(None))
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_res = await session.execute(acc_stmt)
    acc_map = {acc.vendor_id: acc for acc in acc_res.scalars().all()}

    # Fetch all double-entry ledger entries grouped by account_id
    le_stmt = (
        select(
            LedgerEntry.account_id,
            func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")).label("sum_debit"),
            func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")).label("sum_credit"),
            func.max(LedgerEntry.entry_date).label("last_date"),
            func.count(LedgerEntry.id).label("tx_count"),
        )
        .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
        .where(Voucher.is_void == False)
    )
    if office_id:
        le_stmt = le_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        le_stmt = le_stmt.where(LedgerEntry.entry_date >= fy_start)
    le_stmt = le_stmt.group_by(LedgerEntry.account_id)
    le_res = await session.execute(le_stmt)
    ledger_map = {
        row.account_id: (
            Decimal(str(row.sum_debit)),
            Decimal(str(row.sum_credit)),
            row.last_date,
            row.tx_count,
        )
        for row in le_res.all()
    }

    # Skip fallback full-table Voucher & HireChallan scans unless any vendor has no ledger entries yet
    needs_fallback = any(
        not ((v_acc := acc_map.get(vendor.id)) and v_acc.id in ledger_map)
        for vendor in vendors
    )
    vouchers: List[Voucher] = []
    hire_challans: List[HireChallan] = []
    v_by_vendor_id: Dict[int, List[Voucher]] = {}
    v_by_party_lower: Dict[str, List[Voucher]] = {}
    billed_hc_ids: set = set()
    billed_refs_lower: set = set()
    if needs_fallback:
        v_stmt = select(Voucher).options(raiseload("*")).where(Voucher.is_void == False)
        if office_id:
            v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
        if has_carried and fy_start:
            v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)
        vouchers = list((await session.execute(v_stmt)).scalars().all())
        for v in vouchers:
            if v.vendor_id:
                v_by_vendor_id.setdefault(v.vendor_id, []).append(v)
            if v.party_name:
                v_by_party_lower.setdefault(v.party_name.strip().lower(), []).append(v)
            if v.hire_challan_id:
                billed_hc_ids.add(v.hire_challan_id)
            if v.reference_number:
                billed_refs_lower.add(v.reference_number.strip().lower())

        hc_stmt = (
            select(HireChallan)
            .options(raiseload("*"), selectinload(HireChallan.owner).options(raiseload("*")))
            .where(HireChallan.status != "DRAFT")
        )
        if office_id:
            hc_stmt = hc_stmt.where(HireChallan.issuing_office_id == office_id)
        if has_carried and fy_start:
            hc_stmt = hc_stmt.where(HireChallan.challan_date >= fy_start)
        hire_challans = list((await session.execute(hc_stmt)).scalars().all())

    items: List[schemas.VendorLedgerListItem] = []
    for vendor in vendors:
        v_acc = acc_map.get(vendor.id)
        open_bal, open_type = resolve_account_opening_tuple(v_acc, ob_map, has_carried) if v_acc else (Decimal("0.00"), "CR")
        init_dr = open_bal if open_type == "DR" else Decimal("0.00")
        init_cr = open_bal if open_type == "CR" else Decimal("0.00")

        if v_acc and v_acc.id in ledger_map:
            # Use exact double-entry ledger entries for full parity with Trial Balance and O/S Creditor
            txn_dr, txn_cr, last_date, tx_count = ledger_map[v_acc.id]
            total_debit = init_dr + txn_dr
            total_credit = init_cr + txn_cr
            net_payable = total_credit - total_debit
        else:
            total_debit = Decimal("0.00")   # Payments, Debit Notes
            total_credit = Decimal("0.00")  # Purchase bills, Hire liabilities
            last_date = None
            tx_count = 0

            seen_v_ids: set = set()
            v_matches: List[Voucher] = []
            for cand in v_by_vendor_id.get(vendor.id, []) + v_by_party_lower.get(vendor.name.strip().lower(), []):
                if cand.id not in seen_v_ids:
                    seen_v_ids.add(cand.id)
                    v_matches.append(cand)

            for v in v_matches:
                tx_count += 1
                amt = Decimal(str(v.net_amount or "0.00"))
                v_tds, _ = _extract_vendor_voucher_tds(v)
                if not last_date or (v.voucher_date and v.voucher_date > last_date):
                    last_date = v.voucher_date

                # Payment, ATH, BTH, Debit Note = Debit (-DR, reduces payable)
                if v.voucher_type in [
                    VoucherType.PAYMENT_VOUCHER.value,
                    VoucherType.PAYMENT_ATH.value,
                    VoucherType.PAYMENT_BTH.value,
                    "ATH_PAYMENT",
                    "BTH_PAYMENT",
                    VoucherType.DEBIT_NOTE.value,
                ]:
                    total_debit += amt + v_tds
                    if v_tds > Decimal("0.00"):
                        tx_count += 1
                # Purchase, Hire Challan, Credit Note = Credit (+CR Gross payable; TDS shown as separate Dr)
                elif v.voucher_type in [
                    VoucherType.NORMAL_PURCHASE.value,
                    VoucherType.GENERAL_PURCHASE.value,
                    VoucherType.HIRE_CHALLAN.value,
                    VoucherType.CREDIT_NOTE.value,
                ]:
                    total_credit += amt + v_tds
                    if v_tds > Decimal("0.00"):
                        total_debit += v_tds
                        tx_count += 1

            # Match confirmed Hire Challans for this vendor (excluding ones already billed via voucher)
            v_lower = vendor.name.strip().lower()
            for hc in hire_challans:
                is_hc_match = (
                    (hc.vendor_id == vendor.id)
                    or (hc.owner and hc.owner.name.strip().lower() == v_lower)
                    or (hc.vendor_ref_no and hc.vendor_ref_no.strip().lower() == v_lower)
                )
                already_billed = (
                    (hc.id in billed_hc_ids)
                    or (hc.challan_number and hc.challan_number.strip().lower() in billed_refs_lower)
                )
                if is_hc_match and not already_billed:
                    tx_count += 1
                    hc_payable = Decimal(str(hc.net_payable_amount or hc.hire_rate or "0.00"))
                    hc_tds = Decimal(str(hc.tds_amount or "0.00"))
                    total_credit += hc_payable + hc_tds
                    if hc_tds > Decimal("0.00"):
                        total_debit += hc_tds
                        tx_count += 1
                    if not last_date or (hc.challan_date and hc.challan_date > last_date):
                        last_date = hc.challan_date

            # Net outstanding payable
            net_opening = open_bal if open_type == "CR" else -open_bal
            net_payable = net_opening + total_credit - total_debit

        if net_payable > Decimal("0.00"):
            bal_type = "CR"
            outstanding_abs = net_payable
        elif net_payable < Decimal("0.00"):
            bal_type = "DR"
            outstanding_abs = abs(net_payable)
        else:
            bal_type = "NIL"
            outstanding_abs = Decimal("0.00")

        v_code = (v_acc.code if (v_acc and v_acc.code) else f"VEND-{vendor.id:04d}")

        items.append(
            schemas.VendorLedgerListItem(
                id=vendor.id,
                name=vendor.name,
                code=v_code,
                phone=vendor.phone,
                email=vendor.email,
                gstin=vendor.gstin,
                pan=vendor.pan,
                opening_balance=open_bal,
                opening_balance_type=open_type,
                total_debit=total_debit,
                total_credit=total_credit,
                outstanding_payable=outstanding_abs,
                balance_type=bal_type,
                last_transaction_date=last_date,
                transaction_count=tx_count,
                issuing_office_id=vendor.issuing_office_id,
                issuing_office_name=vendor.issuing_office.name if vendor.issuing_office else None,
            )
        )

    return items


async def get_vendor_ledger_detail(
    session: AsyncSession,
    vendor_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.DetailedLedgerResponse:
    """
    Get complete chronological financial statement for a specific vendor.
    Captures Purchases, Freight Payables (Hire Challans), ATH/BTH disbursements,
    vendor payments, and Debit/Credit notes.
    """
    stmt = (
        select(Vendor)
        .options(selectinload(Vendor.issuing_office))
        .where(Vendor.id == vendor_id)
    )
    res = await session.execute(stmt)
    vendor = res.scalar_one_or_none()
    if not vendor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Vendor #{vendor_id} not found")
    if office_id is not None and vendor.issuing_office_id != office_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Vendor belongs to another issuing office.")

    # Auto-link or fetch dedicated Account
    account = await get_or_create_party_account(
        session, "VENDOR", vendor.id, vendor.name, f"VEND-{vendor.id:04d}", office_id=vendor.issuing_office_id or office_id
    )

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(
        session, derive_financial_year(from_date or to_date), office_id=account.issuing_office_id or office_id
    )
    initial_bal, _init_t = resolve_account_opening_tuple(account, ob_map, has_carried)
    initial_cr = initial_bal if _init_t == "CR" else Decimal("0.00")
    initial_dr = initial_bal if _init_t == "DR" else Decimal("0.00")

    # Gather matching vouchers
    v_stmt = (
        select(Voucher)
        .options(selectinload(Voucher.hire_challan), selectinload(Voucher.lr))
        .where(
            or_(
                Voucher.vendor_id == vendor.id,
                Voucher.account_id == account.id,
                Voucher.party_name.ilike(vendor.name),
            )
        )
    )
    if office_id:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)

    v_res = await session.execute(v_stmt)
    all_vouchers = list(v_res.scalars().all())

    # Gather matching confirmed Hire Challans
    hc_stmt = (
        select(HireChallan)
        .options(selectinload(HireChallan.owner), selectinload(HireChallan.lr))
        .where(
            HireChallan.status != "DRAFT",
            or_(
                HireChallan.vendor_id == vendor.id,
                HireChallan.owner.has(name=vendor.name),
                HireChallan.vendor_ref_no.ilike(vendor.name),
            )
        )
    )
    if office_id:
        hc_stmt = hc_stmt.where(HireChallan.issuing_office_id == office_id)
    if has_carried and fy_start:
        hc_stmt = hc_stmt.where(HireChallan.challan_date >= fy_start)

    hc_res = await session.execute(hc_stmt)
    hire_challans = list(hc_res.scalars().all())

    # Build raw transaction timeline
    raw_txs: List[Dict[str, Any]] = []

    # For trip vouchers (TRIP_ADVANCE / PAYMENT_ATD / TRIP_EXPENSE), only include those that
    # actually posted Dr/Cr entries to this vendor's ledger account (e.g., VENDOR_PAYMENT advances).
    trip_v_ids = [
        v.id for v in all_vouchers
        if v.voucher_type in ("TRIP_ADVANCE", "PAYMENT_ATD", "TRIP_EXPENSE")
    ]
    trip_v_le_map: Dict[int, Tuple[Decimal, Decimal]] = {}
    if trip_v_ids:
        le_rows = (
            await session.execute(
                select(
                    LedgerEntry.voucher_id,
                    func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                    func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                )
                .where(
                    LedgerEntry.voucher_id.in_(trip_v_ids),
                    LedgerEntry.account_id == account.id,
                    LedgerEntry.is_reversal == False,
                )
                .group_by(LedgerEntry.voucher_id)
            )
        ).all()
        trip_v_le_map = {
            vid: (Decimal(str(dr or "0.00")), Decimal(str(cr or "0.00")))
            for vid, dr, cr in le_rows
        }

    for v in all_vouchers:
        amt = Decimal(str(v.net_amount or "0.00"))
        v_tds, v_sec = _extract_vendor_voucher_tds(v)
        if v.voucher_type in ("TRIP_ADVANCE", "PAYMENT_ATD", "TRIP_EXPENSE"):
            le_pair = trip_v_le_map.get(v.id)
            if not le_pair or (le_pair[0] <= Decimal("0.00") and le_pair[1] <= Decimal("0.00")):
                continue
            debit, credit = le_pair
            has_separate_tds = False
        else:
            is_payment = v.voucher_type in [
                VoucherType.PAYMENT_VOUCHER.value,
                VoucherType.PAYMENT_ATH.value,
                VoucherType.PAYMENT_BTH.value,
                "ATH_PAYMENT",
                "BTH_PAYMENT",
                VoucherType.DEBIT_NOTE.value,
            ]
            has_separate_tds = v_tds > Decimal("0.00") and (
                is_payment
                or v.voucher_type in [
                    VoucherType.HIRE_CHALLAN.value,
                    VoucherType.NORMAL_PURCHASE.value,
                    VoucherType.GENERAL_PURCHASE.value,
                ]
            )
            debit = amt if is_payment else Decimal("0.00")
            credit = Decimal("0.00") if is_payment else (amt + (v_tds if has_separate_tds else Decimal("0.00")))
        ref_str = v.reference_number or (f"LR {v.lr.lr_number}" if v.lr else None)
        src_type = (
            "TRIP_ADVANCE" if v.voucher_type in ("TRIP_ADVANCE", "PAYMENT_ATD")
            else ("HIRE_CHALLAN" if v.hire_challan_id else ("LR" if v.lr_id else "VOUCHER"))
        )
        src_id = v.hire_challan_id or v.lr_id or v.id

        raw_txs.append({
            "id": f"v-{v.id}",
            "date": v.voucher_date,
            "voucher_id": v.id,
            "voucher_number": v.voucher_number,
            "voucher_type": v.voucher_type,
            "reference_number": ref_str,
            "particulars": v.narration or f"{v.voucher_type.replace('_', ' ').title()} - {v.voucher_number}",
            "debit_amount": debit,
            "credit_amount": credit,
            "status": "VOIDED" if v.is_void else "POSTED",
            "is_void": v.is_void,
            "source_type": src_type,
            "source_id": src_id,
        })
        if has_separate_tds:
            raw_txs.append({
                "id": f"v-{v.id}-tds",
                "date": v.voucher_date,
                "voucher_id": v.id,
                "voucher_number": f"{v.voucher_number}-TDS",
                "voucher_type": "TDS_DEDUCTION",
                "reference_number": ref_str,
                "particulars": f"TDS Deducted u/s {v_sec} on {ref_str or v.voucher_number}",
                "debit_amount": v_tds,
                "credit_amount": Decimal("0.00"),
                "status": "VOIDED" if v.is_void else "POSTED",
                "is_void": v.is_void,
                "source_type": src_type,
                "source_id": src_id,
            })

    for hc in hire_challans:
        # Check if already posted as voucher to avoid duplicates
        existing_v = any(v.hire_challan_id == hc.id for v in all_vouchers)
        if not existing_v:
            hc_payable = Decimal(str(hc.net_payable_amount or hc.hire_rate or "0.00"))
            hc_tds = Decimal(str(hc.tds_amount or "0.00"))
            hc_ref = f"Truck {hc.vehicle_number}" + (f" | LR {hc.lr.lr_number}" if hc.lr else "")
            raw_txs.append({
                "id": f"hc-{hc.id}",
                "date": hc.challan_date,
                "voucher_id": None,
                "voucher_number": hc.challan_number,
                "voucher_type": "HIRE_CHALLAN_LIABILITY",
                "reference_number": hc_ref,
                "particulars": f"Freight Payable for Hired Vehicle {hc.vehicle_number} ({hc.from_location or 'Origin'} -> {hc.to_location or 'Dest'})",
                "debit_amount": Decimal("0.00"),
                "credit_amount": hc_payable + hc_tds,
                "status": hc.status,
                "is_void": False,
                "source_type": "HIRE_CHALLAN",
                "source_id": hc.id,
            })
            if hc_tds > Decimal("0.00"):
                raw_txs.append({
                    "id": f"hc-{hc.id}-tds",
                    "date": hc.challan_date,
                    "voucher_id": None,
                    "voucher_number": f"{hc.challan_number}-TDS",
                    "voucher_type": "TDS_DEDUCTION",
                    "reference_number": hc_ref,
                    "particulars": f"TDS Deducted u/s 194C on {hc.challan_number}",
                    "debit_amount": hc_tds,
                    "credit_amount": Decimal("0.00"),
                    "status": hc.status,
                    "is_void": False,
                    "source_type": "HIRE_CHALLAN",
                    "source_id": hc.id,
                })

    # Calculate prior opening balance if from_date is set
    prior_dr = Decimal("0.00")
    prior_cr = Decimal("0.00")
    if from_date:
        for tx in raw_txs:
            if not tx["is_void"] and tx["date"] and tx["date"] < from_date:
                prior_dr += tx["debit_amount"]
                prior_cr += tx["credit_amount"]

    eff_cr = initial_cr + prior_cr
    eff_dr = initial_dr + prior_dr
    if eff_cr >= eff_dr:
        opening_balance = eff_cr - eff_dr
        opening_balance_type = "CR"
    else:
        opening_balance = eff_dr - eff_cr
        opening_balance_type = "DR"

    # Filter by period
    period_txs = []
    for tx in raw_txs:
        if from_date and tx["date"] and tx["date"] < from_date:
            continue
        if to_date and tx["date"] and tx["date"] > to_date:
            continue
        if tx_type and tx_type.upper() != "ALL":
            if tx["voucher_type"].upper() != tx_type.upper():
                continue
        period_txs.append(tx)

    # Chronological sort
    period_txs.sort(key=lambda x: (x["date"] or date.min, str(x["id"])))

    # Compute running balance (CR is positive for payables)
    transactions: List[schemas.LedgerTransaction] = []
    current_running = (opening_balance if opening_balance_type == "CR" else -opening_balance)
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")

    for tx in period_txs:
        dr = tx["debit_amount"]
        cr = tx["credit_amount"]
        if not tx["is_void"]:
            current_running += (cr - dr)
            total_debit += dr
            total_credit += cr

        bal_type = "CR" if current_running >= Decimal("0.00") else "DR"

        transactions.append(
            schemas.LedgerTransaction(
                id=tx["id"],
                entry_date=tx["date"],
                voucher_id=tx["voucher_id"],
                voucher_number=tx["voucher_number"],
                voucher_type=tx["voucher_type"],
                reference_number=tx["reference_number"],
                particulars=tx["particulars"],
                debit_amount=dr,
                credit_amount=cr,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status=tx["status"],
                is_void=tx["is_void"],
                is_reversal=False,
                source_type=tx["source_type"],
                source_id=tx["source_id"],
            )
        )

    # Search filter
    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    # Closing Balance
    if current_running >= Decimal("0.00"):
        closing_balance = current_running
        closing_balance_type = "CR"
    else:
        closing_balance = abs(current_running)
        closing_balance_type = "DR"

    party_details = schemas.PartyDetails(
        id=vendor.id,
        name=vendor.name,
        code=f"VEND-{vendor.id:04d}",
        phone=vendor.phone,
        email=vendor.email,
        gstin=vendor.gstin,
        pan=vendor.pan,
        address=vendor.address,
        city=vendor.city,
        state=vendor.state,
        pincode=vendor.pincode,
        issuing_office_name=vendor.issuing_office.name if vendor.issuing_office else None,
    )

    return schemas.DetailedLedgerResponse(
        category="VENDOR",
        party=party_details,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 4. Driver Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def list_driver_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    search: Optional[str] = None,
) -> List[schemas.DriverLedgerListItem]:
    """
    Fetch all Drivers from Driver Master and compute their opening balance,
    total advances (Trip Advances + Payments), total settled expenses (Trip Expenses),
    and current net balance (Recoverable / Payable).
    """
    stmt = (
        select(Driver)
        .where(or_(Driver.is_active == True, Driver.is_active.is_(None)))
        .order_by(Driver.name.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Driver.issuing_office_id == office_id)

    if search:
        clean_s = re.sub(r"^(?:driver|chalak|sarathi)\s+", "", search.strip(), flags=re.I).strip()
        s_term = f"%{clean_s}%"
        conds = [
            Driver.name.ilike(s_term),
            Driver.phone.ilike(s_term),
            Driver.license_number.ilike(s_term),
        ]
        # Also match individual tokens if search includes name and code (e.g. "Parth DRV-0001")
        for tok in clean_s.split():
            if len(tok) >= 2 and not tok.upper().startswith("DRV"):
                conds.append(Driver.name.ilike(f"%{tok}%"))
            m_id = re.search(r"^(?:DRV-?)?(\d+)$", tok, re.I)
            if m_id:
                try:
                    conds.append(Driver.id == int(m_id.group(1)))
                except ValueError:
                    pass
        stmt = stmt.where(or_(*conds))

    res = await session.execute(stmt)
    drivers = list(res.scalars().all())

    # Fetch trip advances with scalar fields and pre-index (exclude voided)
    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(session, None, office_id=office_id)

    adv_stmt = select(
        TripAdvance.id,
        TripAdvance.driver_id,
        TripAdvance.driver_name,
        TripAdvance.advance_amount,
        TripAdvance.settled_amount,
        TripAdvance.advance_date,
        TripAdvance.trip_expense_id,
    ).where(TripAdvance.is_void == False)
    if office_id is not None:
        adv_stmt = adv_stmt.where(TripAdvance.issuing_office_id == office_id)
    if has_carried and fy_start:
        adv_stmt = adv_stmt.where(TripAdvance.advance_date >= fy_start)
    adv_res = await session.execute(adv_stmt)
    adv_rows = adv_res.all()
    adv_by_id = defaultdict(list)
    adv_by_name = defaultdict(list)
    for row in adv_rows:
        aid, did, dname, a_amt, s_amt, a_date, te_id = row
        item = {
            "id": aid,
            "advance_amount": Decimal(str(a_amt or "0.00")),
            "settled_amount": Decimal(str(s_amt or "0.00")),
            "date": a_date,
            "trip_expense_id": te_id,
        }
        if did:
            adv_by_id[did].append(item)
        if dname:
            adv_by_name[dname.strip().lower()].append(item)

    # Fetch Driver Settlements (to avoid double counting settled advances & include additional payments / refunds)
    from app.tenant_db.models import DriverSettlement
    ds_stmt = select(
        DriverSettlement.driver_id,
        DriverSettlement.additional_payment_amount,
        DriverSettlement.refund_received_amount,
        DriverSettlement.settlement_date,
        DriverSettlement.settled_advance_ids,
    ).where(DriverSettlement.is_void == False)
    if office_id is not None:
        ds_stmt = ds_stmt.where(DriverSettlement.issuing_office_id == office_id)
    if has_carried and fy_start:
        ds_stmt = ds_stmt.where(DriverSettlement.settlement_date >= fy_start)
    ds_rows = (await session.execute(ds_stmt)).all()
    ds_by_driver = defaultdict(list)
    ds_settled_adv_ids = set()
    for d_id, add_p, ref_r, s_date, s_advs in ds_rows:
        ds_by_driver[d_id].append({
            "add": Decimal(str(add_p or "0.00")),
            "ref": Decimal(str(ref_r or "0.00")),
            "date": s_date,
        })
        for entry in (s_advs or []):
            if isinstance(entry, dict) and entry.get("advance_id"):
                ds_settled_adv_ids.add(int(entry["advance_id"]))

    # Fetch trip expenses with scalar fields and pre-index (exclude void/rejected and company-paid expenses)
    exp_stmt = select(
        TripExpense.id,
        TripExpense.driver_id,
        TripExpense.driver_name,
        TripExpense.amount,
        TripExpense.driver_expense_total,
        TripExpense.is_settlement,
        TripExpense.expense_date,
    ).where(
        TripExpense.is_void == False,
        TripExpense.status != "REJECTED",
        or_(TripExpense.paid_by.is_(None), TripExpense.paid_by != "COMPANY"),
        func.upper(func.coalesce(TripExpense.payment_mode, "")) != "FASTAG",
    )
    if office_id is not None:
        exp_stmt = exp_stmt.where(TripExpense.issuing_office_id == office_id)
    if has_carried and fy_start:
        exp_stmt = exp_stmt.where(TripExpense.expense_date >= fy_start)
    exp_res = await session.execute(exp_stmt)
    exp_rows = exp_res.all()
    exp_by_id = defaultdict(list)
    exp_by_name = defaultdict(list)
    for row in exp_rows:
        eid, did, dname, e_amt, drv_exp_amt, is_set, e_date = row
        eff_amt = Decimal(str(drv_exp_amt or "0.00")) if is_set else Decimal(str(e_amt or "0.00"))
        item = {
            "id": eid,
            "amount": eff_amt,
            "date": e_date,
        }
        if did:
            exp_by_id[did].append(item)
        if dname:
            exp_by_name[dname.strip().lower()].append(item)

    # Fetch direct vouchers linked to drivers (excluding TripAdvance/TripExpense/ATD/DriverSettlement and Market Hire Challan Vendor vouchers)
    v_stmt = select(
        Voucher.id,
        Voucher.driver_id,
        Voucher.party_name,
        Voucher.voucher_type,
        Voucher.net_amount,
        Voucher.voucher_date,
    ).where(
        Voucher.is_void == False,
        Voucher.driver_id.is_not(None),
        Voucher.hire_challan_id.is_(None),
        or_(Voucher.party_type.is_(None), Voucher.party_type.notin_(["VENDOR", "VEHICLE_OWNER"])),
        Voucher.voucher_type.notin_([
            "TRIP_ADVANCE", "TRIP_EXPENSE", "PAYMENT_ATD", "DRIVER_SETTLEMENT",
            "HIRE_CHALLAN", "PAYMENT_ATH", "PAYMENT_BTH", "ATH_PAYMENT", "BTH_PAYMENT",
            "NORMAL_PURCHASE", "GENERAL_PURCHASE",
        ]),
    )
    if office_id is not None:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)
    v_res = await session.execute(v_stmt)
    v_rows = v_res.all()
    v_by_id = defaultdict(list)
    v_by_name = defaultdict(list)
    for row in v_rows:
        vid, did, dname, vtype, v_amt, v_date = row
        item = {
            "id": vid,
            "type": vtype,
            "amount": Decimal(str(v_amt or "0.00")),
            "date": v_date,
        }
        if did:
            v_by_id[did].append(item)
        if dname:
            v_by_name[dname.strip().lower()].append(item)

    # Map accounts
    acc_stmt = select(Account).where(Account.driver_id.is_not(None))
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_res = await session.execute(acc_stmt)
    acc_map = {acc.driver_id: acc for acc in acc_res.scalars().all()}

    items: List[schemas.DriverLedgerListItem] = []
    for driver in drivers:
        d_acc = acc_map.get(driver.id)
        open_bal, open_type = resolve_account_opening_tuple(d_acc, ob_map, has_carried) if d_acc else (Decimal("0.00"), "DR")

        total_advances = Decimal("0.00")   # Debits (Money given to driver)
        total_expenses = Decimal("0.00")   # Credits (Expenses settled by driver)
        last_date: Optional[date] = None
        tx_count = 0

        # Trip Advances (indexed O(1))
        seen_adv = set()
        c_advances = []
        for a in adv_by_id.get(driver.id, []):
            if a["id"] not in seen_adv:
                seen_adv.add(a["id"])
                c_advances.append(a)
        if driver.name:
            for a in adv_by_name.get(driver.name.strip().lower(), []):
                if a["id"] not in seen_adv:
                    seen_adv.add(a["id"])
                    c_advances.append(a)

        for adv in c_advances:
            tx_count += 1
            adv_amt = adv["advance_amount"]
            settled_amt = adv["settled_amount"]
            total_advances += adv_amt
            # Only credit direct/manual settlements not already backed by a TripExpense or DriverSettlement
            if settled_amt > Decimal("0.00") and not adv.get("trip_expense_id") and adv["id"] not in ds_settled_adv_ids:
                total_expenses += settled_amt
            if not last_date or (adv["date"] and adv["date"] > last_date):
                last_date = adv["date"]

        for ds_item in ds_by_driver.get(driver.id, []):
            tx_count += 1
            total_advances += ds_item["add"]
            total_expenses += ds_item["ref"]
            if not last_date or (ds_item["date"] and ds_item["date"] > last_date):
                last_date = ds_item["date"]

        # Trip Expenses (indexed O(1))
        seen_exp = set()
        c_expenses = []
        for e in exp_by_id.get(driver.id, []):
            if e["id"] not in seen_exp:
                seen_exp.add(e["id"])
                c_expenses.append(e)
        if driver.name:
            for e in exp_by_name.get(driver.name.strip().lower(), []):
                if e["id"] not in seen_exp:
                    seen_exp.add(e["id"])
                    c_expenses.append(e)

        for exp in c_expenses:
            tx_count += 1
            exp_amt = exp["amount"]
            total_expenses += exp_amt
            if not last_date or (exp["date"] and exp["date"] > last_date):
                last_date = exp["date"]

        # Direct Vouchers (indexed O(1))
        seen_v = set()
        c_vouchers = []
        for v in v_by_id.get(driver.id, []):
            if v["id"] not in seen_v:
                seen_v.add(v["id"])
                c_vouchers.append(v)
        if driver.name:
            for v in v_by_name.get(driver.name.strip().lower(), []):
                if v["id"] not in seen_v:
                    seen_v.add(v["id"])
                    c_vouchers.append(v)

        for v in c_vouchers:
            tx_count += 1
            v_amt = v["amount"]
            if v["type"] == VoucherType.PAYMENT_VOUCHER.value:
                total_advances += v_amt
            else:
                total_expenses += v_amt
            if not last_date or (v["date"] and v["date"] > last_date):
                last_date = v["date"]

        # Net Driver Balance (DR is recoverable from driver)
        net_opening = open_bal if open_type == "DR" else -open_bal
        net_balance = net_opening + total_advances - total_expenses

        if net_balance > Decimal("0.00"):
            bal_type = "DR"  # Driver owes company money (Recoverable)
            cur_bal = net_balance
        elif net_balance < Decimal("0.00"):
            bal_type = "CR"  # Company owes driver reimbursement (Payable)
            cur_bal = abs(net_balance)
        else:
            bal_type = "NIL"
            cur_bal = Decimal("0.00")

        items.append(
            schemas.DriverLedgerListItem(
                id=driver.id,
                name=driver.name,
                driver_id=f"DRV-{driver.id:04d}",
                phone=driver.phone,
                license_number=driver.license_number,
                dl_status=driver.dl_status,
                opening_balance=open_bal,
                opening_balance_type=open_type,
                total_advances=total_advances,
                total_expenses=total_expenses,
                current_balance=cur_bal,
                balance_type=bal_type,
                last_transaction_date=last_date,
                transaction_count=tx_count,
            )
        )

    return items


async def get_driver_ledger_detail(
    session: AsyncSession,
    driver_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.DetailedLedgerResponse:
    """
    Get complete chronological financial statement for a specific driver.
    Captures Trip Advances, Approved Trip Expenses (Fuel, Toll, Mamul, Repair),
    Direct driver disbursements, and Balance settlements.
    """
    stmt = select(Driver).where(Driver.id == driver_id)
    res = await session.execute(stmt)
    driver = res.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Driver #{driver_id} not found")
    if office_id is not None and driver.issuing_office_id != office_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Driver belongs to another issuing office.")

    account = await get_or_create_party_account(
        session, "DRIVER", driver.id, driver.name, f"DRV-{driver.id:04d}", office_id=driver.issuing_office_id or office_id
    )

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(
        session, derive_financial_year(from_date or to_date), office_id=account.issuing_office_id or office_id
    )
    initial_bal, _init_t = resolve_account_opening_tuple(account, ob_map, has_carried)
    initial_dr = initial_bal if _init_t == "DR" else Decimal("0.00")
    initial_cr = initial_bal if _init_t == "CR" else Decimal("0.00")

    # Fetch Trip Advances (exclude voided)
    adv_stmt = select(TripAdvance).options(selectinload(TripAdvance.lr), selectinload(TripAdvance.vendor)).where(
        TripAdvance.is_void == False,
        or_(
            TripAdvance.driver_id == driver.id,
            TripAdvance.driver_name.ilike(driver.name),
        )
    )
    if office_id is not None:
        adv_stmt = adv_stmt.where(TripAdvance.issuing_office_id == office_id)
    if has_carried and fy_start:
        adv_stmt = adv_stmt.where(TripAdvance.advance_date >= fy_start)
    adv_res = await session.execute(adv_stmt)
    advances = list(adv_res.scalars().all())

    # Fetch Driver Settlements (to include additional payments / refunds & avoid double-counting settled advances)
    from app.tenant_db.models import DriverSettlement
    ds_stmt = select(DriverSettlement).options(selectinload(DriverSettlement.lr)).where(
        DriverSettlement.is_void == False,
        DriverSettlement.driver_id == driver.id,
    )
    if office_id is not None:
        ds_stmt = ds_stmt.where(DriverSettlement.issuing_office_id == office_id)
    if has_carried and fy_start:
        ds_stmt = ds_stmt.where(DriverSettlement.settlement_date >= fy_start)
    settlements = list((await session.execute(ds_stmt)).scalars().all())
    ds_settled_adv_ids = set()
    for ds in settlements:
        for entry in (ds.settled_advance_ids or []):
            if isinstance(entry, dict) and entry.get("advance_id"):
                ds_settled_adv_ids.add(int(entry["advance_id"]))

    # Fetch Trip Expenses (exclude void/rejected and company-paid expenses)
    exp_stmt = select(TripExpense).options(selectinload(TripExpense.lr)).where(
        TripExpense.is_void == False,
        TripExpense.status != "REJECTED",
        or_(TripExpense.paid_by.is_(None), TripExpense.paid_by != "COMPANY"),
        func.upper(func.coalesce(TripExpense.payment_mode, "")) != "FASTAG",
        or_(
            TripExpense.driver_id == driver.id,
            TripExpense.driver_name.ilike(driver.name),
        )
    )
    if office_id is not None:
        exp_stmt = exp_stmt.where(TripExpense.issuing_office_id == office_id)
    if has_carried and fy_start:
        exp_stmt = exp_stmt.where(TripExpense.expense_date >= fy_start)
    exp_res = await session.execute(exp_stmt)
    expenses = list(exp_res.scalars().all())

    # Fetch Direct Vouchers (excluding auto-posted trip vouchers and Market Hire Challan Vendor vouchers)
    v_stmt = select(Voucher).options(selectinload(Voucher.lr)).where(
        Voucher.hire_challan_id.is_(None),
        or_(Voucher.party_type.is_(None), Voucher.party_type.notin_(["VENDOR", "VEHICLE_OWNER"])),
        Voucher.voucher_type.notin_([
            "TRIP_ADVANCE", "TRIP_EXPENSE", "PAYMENT_ATD", "DRIVER_SETTLEMENT",
            "HIRE_CHALLAN", "PAYMENT_ATH", "PAYMENT_BTH", "ATH_PAYMENT", "BTH_PAYMENT",
            "NORMAL_PURCHASE", "GENERAL_PURCHASE",
        ]),
        or_(
            Voucher.driver_id == driver.id,
            Voucher.account_id == account.id,
            Voucher.party_name.ilike(driver.name),
        )
    )
    if office_id is not None:
        v_stmt = v_stmt.where(Voucher.issuing_office_id == office_id)
    if has_carried and fy_start:
        v_stmt = v_stmt.where(Voucher.voucher_date >= fy_start)
    v_res = await session.execute(v_stmt)
    vouchers = list(v_res.scalars().all())

    # Build transaction timeline
    raw_txs: List[Dict[str, Any]] = []

    # 1. Trip Advances
    for adv in advances:
        adv_amt = Decimal(str(adv.advance_amount or "0.00"))
        settled_amt = Decimal(str(adv.settled_amount or "0.00"))
        if (getattr(adv, "transaction_type", None) or "").upper() == "VENDOR_PAYMENT" or (adv.payment_mode or "").upper() == "VENDOR_DIRECT":
            v_label = f" ({adv.vendor.name})" if getattr(adv, "vendor", None) else ""
            adv_desc = f"Trip Fuel/Direct Advance paid by Vendor{v_label}"
        else:
            adv_desc = f"Trip Cash/Fuel Advance via {adv.payment_mode or 'Cash'}"
        raw_txs.append({
            "id": f"adv-{adv.id}",
            "date": adv.advance_date,
            "voucher_id": None,
            "voucher_number": adv.advance_number,
            "voucher_type": "TRIP_ADVANCE",
            "reference_number": (f"LR {adv.lr.lr_number}" if adv.lr else f"Vehicle {adv.vehicle_number}"),
            "particulars": adv_desc + (f" - {adv.remarks}" if adv.remarks else ""),
            "debit_amount": adv_amt,
            "credit_amount": Decimal("0.00"),
            "status": adv.status or "POSTED",
            "is_void": False,
            "source_type": "TRIP_ADVANCE",
            "source_id": adv.id,
        })
        # If there is direct advance settlement recorded (not via TripExpense or DriverSettlement)
        if settled_amt > Decimal("0.00") and not getattr(adv, "trip_expense_id", None) and adv.id not in ds_settled_adv_ids:
            raw_txs.append({
                "id": f"adv-set-{adv.id}",
                "date": adv.settlement_date or adv.advance_date,
                "voucher_id": None,
                "voucher_number": f"{adv.advance_number}-SET",
                "voucher_type": "ADVANCE_SETTLEMENT",
                "reference_number": adv.advance_number,
                "particulars": f"Advance balance refund/settlement for {adv.advance_number}",
                "debit_amount": Decimal("0.00"),
                "credit_amount": settled_amt,
                "status": "SETTLED",
                "is_void": False,
                "source_type": "TRIP_ADVANCE",
                "source_id": adv.id,
            })

    # 1b. Driver Settlements (Additional Payments DR / Refunds CR)
    for ds in settlements:
        add_p = Decimal(str(ds.additional_payment_amount or "0.00"))
        ref_r = Decimal(str(ds.refund_received_amount or "0.00"))
        if add_p > Decimal("0.00") or ref_r > Decimal("0.00"):
            raw_txs.append({
                "id": f"ds-{ds.id}",
                "date": ds.settlement_date,
                "voucher_id": ds.voucher_id,
                "voucher_number": ds.settlement_number,
                "voucher_type": "DRIVER_SETTLEMENT",
                "reference_number": (f"LR {ds.lr.lr_number}" if ds.lr else f"Vehicle {ds.vehicle_number}"),
                "particulars": (
                    f"Driver Settlement {ds.settlement_number}: Additional payment via {ds.payment_mode}"
                    if add_p > Decimal("0.00")
                    else f"Driver Settlement {ds.settlement_number}: Advance refund received via {ds.payment_mode}"
                ),
                "debit_amount": add_p,
                "credit_amount": ref_r,
                "status": ds.status,
                "is_void": False,
                "source_type": "DRIVER_SETTLEMENT",
                "source_id": ds.id,
            })

    # 2. Trip Expenses
    for exp in expenses:
        is_set = bool(getattr(exp, "is_settlement", False))
        drv_exp = Decimal(str(getattr(exp, "driver_expense_total", 0) or "0.00"))
        exp_amt = drv_exp if is_set else Decimal(str(exp.amount or "0.00"))
        cat = exp.expense_category or "GENERAL"
        raw_txs.append({
            "id": f"exp-{exp.id}",
            "date": exp.expense_date,
            "voucher_id": None,
            "voucher_number": exp.expense_number,
            "voucher_type": "TRIP_EXPENSE",
            "reference_number": (f"Receipt #{exp.receipt_number}" if exp.receipt_number else f"Vehicle {exp.vehicle_number}"),
            "particulars": f"En-route {cat} Expense" + (f" at {exp.plaza_name}" if exp.plaza_name else "") + (f" ({exp.remarks})" if exp.remarks else ""),
            "debit_amount": Decimal("0.00"),
            "credit_amount": exp_amt,
            "status": exp.status or "APPROVED",
            "is_void": False,
            "source_type": "TRIP_EXPENSE",
            "source_id": exp.id,
        })

    # 3. Direct Vouchers
    for v in vouchers:
        v_amt = Decimal(str(v.net_amount or "0.00"))
        is_payment = v.voucher_type == VoucherType.PAYMENT_VOUCHER.value
        raw_txs.append({
            "id": f"v-{v.id}",
            "date": v.voucher_date,
            "voucher_id": v.id,
            "voucher_number": v.voucher_number,
            "voucher_type": v.voucher_type,
            "reference_number": v.reference_number or (f"LR {v.lr.lr_number}" if v.lr else None),
            "particulars": v.narration or f"Driver Disbursement {v.voucher_number}",
            "debit_amount": v_amt if is_payment else Decimal("0.00"),
            "credit_amount": Decimal("0.00") if is_payment else v_amt,
            "status": "VOIDED" if v.is_void else "POSTED",
            "is_void": v.is_void,
            "source_type": "VOUCHER",
            "source_id": v.id,
        })

    # Calculate prior opening balance if from_date is set
    prior_dr = Decimal("0.00")
    prior_cr = Decimal("0.00")
    if from_date:
        for tx in raw_txs:
            if not tx["is_void"] and tx["date"] and tx["date"] < from_date:
                prior_dr += tx["debit_amount"]
                prior_cr += tx["credit_amount"]

    eff_dr = initial_dr + prior_dr
    eff_cr = initial_cr + prior_cr
    if eff_dr >= eff_cr:
        opening_balance = eff_dr - eff_cr
        opening_balance_type = "DR"
    else:
        opening_balance = eff_cr - eff_dr
        opening_balance_type = "CR"

    # Filter period
    period_txs = []
    for tx in raw_txs:
        if from_date and tx["date"] and tx["date"] < from_date:
            continue
        if to_date and tx["date"] and tx["date"] > to_date:
            continue
        if tx_type and tx_type.upper() != "ALL":
            if tx["voucher_type"].upper() != tx_type.upper():
                continue
        period_txs.append(tx)

    # Sort chronologically
    period_txs.sort(key=lambda x: (x["date"] or date.min, str(x["id"])))

    # Compute running balance (DR is positive = Driver owes company)
    transactions: List[schemas.LedgerTransaction] = []
    current_running = (opening_balance if opening_balance_type == "DR" else -opening_balance)
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")

    for tx in period_txs:
        dr = tx["debit_amount"]
        cr = tx["credit_amount"]
        if not tx["is_void"]:
            current_running += (dr - cr)
            total_debit += dr
            total_credit += cr

        bal_type = "DR" if current_running >= Decimal("0.00") else "CR"

        transactions.append(
            schemas.LedgerTransaction(
                id=tx["id"],
                entry_date=tx["date"],
                voucher_id=tx["voucher_id"],
                voucher_number=tx["voucher_number"],
                voucher_type=tx["voucher_type"],
                reference_number=tx["reference_number"],
                particulars=tx["particulars"],
                debit_amount=dr,
                credit_amount=cr,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status=tx["status"],
                is_void=tx["is_void"],
                is_reversal=False,
                source_type=tx["source_type"],
                source_id=tx["source_id"],
            )
        )

    # Search filter
    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    # Closing Balance
    if current_running >= Decimal("0.00"):
        closing_balance = current_running
        closing_balance_type = "DR"
    else:
        closing_balance = abs(current_running)
        closing_balance_type = "CR"

    party_details = schemas.PartyDetails(
        id=driver.id,
        name=driver.name,
        code=f"DRV-{driver.id:04d}",
        phone=driver.phone,
        license_number=driver.license_number,
        pan=driver.pan_no,
        address=driver.current_address,
    )

    return schemas.DetailedLedgerResponse(
        category="DRIVER",
        party=party_details,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 4b. Staff Imprest Master Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def list_staff_imprest_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
    search: Optional[str] = None,
) -> List[schemas.StaffImprestLedgerListItem]:
    """
    Fetch Employees and their Imprest accounts, computing opening balance,
    total advances given (Debits), total settled expenses/returns (Credits),
    and current net balance.
    """
    emp_stmt = (
        select(EmployeeMaster)
        .where(EmployeeMaster.is_active == True)
        .order_by(EmployeeMaster.name.asc())
    )
    if office_id is not None:
        emp_stmt = emp_stmt.where(EmployeeMaster.issuing_office_id == office_id)
    if search:
        s_term = f"%{search.strip()}%"
        emp_stmt = emp_stmt.where(
            or_(
                EmployeeMaster.name.ilike(s_term),
                EmployeeMaster.employee_code.ilike(s_term),
                EmployeeMaster.department.ilike(s_term),
                EmployeeMaster.phone.ilike(s_term),
            )
        )
    emp_res = await session.execute(emp_stmt)
    all_employees = list(emp_res.scalars().all())

    # Map accounts for employees
    acc_stmt = (
        select(Account)
        .options(
            selectinload(Account.group),
            selectinload(Account.subgroup),
        )
        .where(
            or_(
                Account.employee_id.is_not(None),
                Account.code.like("EMP_IMP_%"),
                Account.name.ilike("Imprest - %"),
            )
        )
    )
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_res = await session.execute(acc_stmt)
    accounts = list(acc_res.scalars().all())
    acc_by_emp_id: Dict[int, Account] = {}
    for a in accounts:
        if a.employee_id:
            acc_by_emp_id[a.employee_id] = a
        elif a.code and a.code.startswith("EMP_IMP_"):
            try:
                emp_id_parsed = int(a.code.replace("EMP_IMP_", ""))
                acc_by_emp_id[emp_id_parsed] = a
            except ValueError:
                pass

    acc_ids = [a.id for a in accounts if a.id]

    _, _, si_has_carried, si_fy_start, si_ob_map = await get_fy_opening_snapshot(
        session, financial_year=derive_financial_year(date.today()), office_id=office_id
    )

    ledger_totals: Dict[int, Dict[str, Any]] = {}
    if acc_ids:
        le_stmt = (
            select(
                LedgerEntry.account_id,
                func.sum(LedgerEntry.debit_amount).label("total_debit"),
                func.sum(LedgerEntry.credit_amount).label("total_credit"),
                func.count(LedgerEntry.id).label("tx_count"),
                func.max(LedgerEntry.entry_date).label("last_date"),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(acc_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
        )
        if si_has_carried and si_fy_start:
            le_stmt = le_stmt.where(LedgerEntry.entry_date >= si_fy_start)
        if office_id is not None:
            le_stmt = le_stmt.where(Voucher.issuing_office_id == office_id)
        le_stmt = le_stmt.group_by(LedgerEntry.account_id)
        le_res = await session.execute(le_stmt)
        for row in le_res.all():
            ledger_totals[row[0]] = {
                "total_debit": Decimal(str(row[1] or "0.00")),
                "total_credit": Decimal(str(row[2] or "0.00")),
                "tx_count": int(row[3] or 0),
                "last_date": row[4],
            }

    items: List[schemas.StaffImprestLedgerListItem] = []
    for emp in all_employees:
        a = acc_by_emp_id.get(emp.id)
        if not a and emp.imprest_account_id:
            for acc_item in accounts:
                if acc_item.id == emp.imprest_account_id:
                    a = acc_item
                    break

        if not emp.is_imprest_active and not a and not search:
            continue

        if a:
            open_bal, open_type = resolve_account_opening_tuple(
                a, si_ob_map, si_has_carried, office_id=a.issuing_office_id
            )
        else:
            open_bal, open_type = Decimal("0.00"), "DR"

        stats = ledger_totals.get(a.id, {}) if a else {}
        total_advances = stats.get("total_debit", Decimal("0.00"))
        total_expenses = stats.get("total_credit", Decimal("0.00"))
        tx_count = stats.get("tx_count", 0)
        last_date = stats.get("last_date", None)

        init_net = open_bal if open_type == "DR" else -open_bal
        net = init_net + total_advances - total_expenses

        if net > Decimal("0.00"):
            bal_type = "DR"
            cur_bal = net
        elif net < Decimal("0.00"):
            bal_type = "CR"
            cur_bal = abs(net)
        else:
            bal_type = "NIL"
            cur_bal = Decimal("0.00")

        items.append(
            schemas.StaffImprestLedgerListItem(
                id=emp.id,
                account_id=a.id if a else None,
                account_name=a.name if a else f"Imprest - {emp.name}",
                account_code=a.code if a else f"EMP_IMP_{emp.id:04d}",
                name=emp.name,
                employee_code=emp.employee_code,
                department=emp.department,
                phone=emp.phone,
                email=emp.email,
                imprest_limit=Decimal(str(emp.imprest_limit or "0.00")),
                is_imprest_active=bool(emp.is_imprest_active),
                primary_group_name="Assets",
                group_name=a.group.name if (a and a.group) else "Current Assets",
                subgroup_name=a.subgroup.name if (a and a.subgroup) else "Staff Imprest & Operating Float",
                opening_balance=open_bal,
                opening_balance_type=open_type,
                total_advances=total_advances,
                total_expenses=total_expenses,
                current_balance=cur_bal,
                balance_type=bal_type,
                last_transaction_date=last_date,
                transaction_count=tx_count,
            )
        )

    return items


async def get_staff_imprest_ledger_detail(
    session: AsyncSession,
    employee_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
    include_unassigned: bool = False,
) -> schemas.DetailedLedgerResponse:
    """
    Get complete chronological financial statement for a specific employee imprest account.
    """
    emp = await session.get(EmployeeMaster, employee_id)
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee #{employee_id} not found")
    if office_id is not None and emp.issuing_office_id != office_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employee belongs to another issuing office.")

    account = await get_or_create_party_account(
        session, "STAFF_IMPREST", emp.id, emp.name, f"EMP_IMP_{emp.id:04d}", office_id=emp.issuing_office_id or office_id
    )

    resp = await get_generic_account_ledger_detail(
        session,
        account_id=account.id,
        from_date=from_date,
        to_date=to_date,
        search=search,
        tx_type=tx_type,
        office_id=office_id,
    )
    resp.category = "STAFF_IMPREST"
    resp.party = schemas.PartyDetails(
        id=emp.id,
        name=emp.name,
        code=f"EMP-{emp.employee_code}" if emp.employee_code else f"EMP-{emp.id:04d}",
        phone=emp.phone,
        pan=emp.pan,
        address=emp.address,
        city=emp.city,
        state=emp.state,
        pincode=emp.pincode,
    )
    return resp


# ------------------------------------------------------------------------------
# 5. Company Bank Accounts Master Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def list_company_bank_account_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
    bank_name: Optional[str] = None,
    account_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> List[schemas.CompanyBankAccountLedgerListItem]:
    stmt = (
        select(CompanyBankAccount)
        .options(
            selectinload(CompanyBankAccount.issuing_office),
            selectinload(CompanyBankAccount.account),
        )
        .order_by(CompanyBankAccount.is_default.desc(), CompanyBankAccount.bank_name.asc())
    )

    if office_id:
        stmt = stmt.where(CompanyBankAccount.issuing_office_id == office_id)

    if not is_admin and user_office_ids is not None:
        stmt = stmt.where(CompanyBankAccount.issuing_office_id.in_(user_office_ids))

    if is_active is not None:
        stmt = stmt.where(CompanyBankAccount.is_active == is_active)

    if account_type:
        stmt = stmt.where(CompanyBankAccount.account_type == account_type)
    else:
        stmt = stmt.where(func.upper(func.coalesce(CompanyBankAccount.account_type, "")) != "CASH")

    if bank_name:
        stmt = stmt.where(CompanyBankAccount.bank_name == bank_name)

    if search:
        s = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                CompanyBankAccount.bank_name.ilike(s),
                CompanyBankAccount.custom_bank_name.ilike(s),
                CompanyBankAccount.account_holder_name.ilike(s),
                CompanyBankAccount.account_number.ilike(s),
                CompanyBankAccount.ifsc_code.ilike(s),
                CompanyBankAccount.branch_name.ilike(s),
                CompanyBankAccount.ledger_name.ilike(s),
            )
        )

    res = await session.execute(stmt)
    accounts = res.scalars().all()

    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(
        session, derive_financial_year(from_date or to_date), office_id=office_id
    )
    eff_from_date = max(from_date, fy_start) if (has_carried and from_date and fy_start) else (fy_start if has_carried else from_date)

    # Locate canonical Cash-in-hand ledger account
    cash_q = select(Account).where(
        or_(Account.code == "ACC_CASH", Account.code == "CASH", Account.name.ilike("%Cash-in-hand%"))
    )
    if office_id is not None:
        cash_q = cash_q.where(Account.issuing_office_id == office_id)
    cash_acc = (await session.execute(cash_q.order_by(Account.id.asc()).limit(1))).scalar_one_or_none()

    items: List[schemas.CompanyBankAccountLedgerListItem] = []

    # Map target accounts per bank account and collect unique account ids (excluding cash ledgers)
    ba_target_accounts = {}
    all_target_acc_ids = set()
    real_bank_accounts = []
    for ba in accounts:
        is_ba_cash = (
            (ba.account_type or "").upper() == "CASH"
            or (cash_acc and ba.account_id == cash_acc.id)
            or (ba.account and (ba.account.code or "").upper() in ("ACC_CASH", "CASH", "ACC_PETTY_CASH"))
        )
        if is_ba_cash:
            continue
        real_bank_accounts.append(ba)
        ba_target_accounts[ba.id] = [ba.account_id]
        if ba.account_id:
            all_target_acc_ids.add(ba.account_id)

    # Batch query ledger entries (1 query instead of N)
    le_batch_data = {}
    if all_target_acc_ids:
        le_batch_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
                func.max(LedgerEntry.entry_date),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(list(all_target_acc_ids)),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
        )
        if office_id is not None:
            le_batch_q = le_batch_q.where(Voucher.issuing_office_id == office_id)
        if eff_from_date:
            le_batch_q = le_batch_q.where(LedgerEntry.entry_date >= eff_from_date)
        if to_date:
            le_batch_q = le_batch_q.where(LedgerEntry.entry_date <= to_date)
        le_batch_q = le_batch_q.group_by(LedgerEntry.account_id)
        for row in (await session.execute(le_batch_q)).all():
            le_batch_data[row[0]] = (row[1], row[2], row[3], row[4])

    # Batch query prior entries if from_date (1 query instead of N)
    prior_batch_data = {}
    if from_date and all_target_acc_ids and (not has_carried or not fy_start or from_date > fy_start):
        prior_batch_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(list(all_target_acc_ids)),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
                LedgerEntry.entry_date < from_date,
            )
        )
        if has_carried and fy_start:
            prior_batch_q = prior_batch_q.where(LedgerEntry.entry_date >= fy_start)
        if office_id is not None:
            prior_batch_q = prior_batch_q.where(Voucher.issuing_office_id == office_id)
        prior_batch_q = prior_batch_q.group_by(LedgerEntry.account_id)
        for row in (await session.execute(prior_batch_q)).all():
            prior_batch_data[row[0]] = (row[1], row[2])

    for ba in real_bank_accounts:
        target_account_ids = ba_target_accounts.get(ba.id, [ba.account_id])

        tot_dr = sum(le_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00"), 0, None))[0] for tid in target_account_ids)
        tot_cr = sum(le_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00"), 0, None))[1] for tid in target_account_ids)
        tx_cnt = sum(le_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00"), 0, None))[2] for tid in target_account_ids)
        last_dates = [le_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00"), 0, None))[3] for tid in target_account_ids if le_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00"), 0, None))[3]]
        last_dt = max(last_dates) if last_dates else None

        if ba.account:
            open_bal, open_t = resolve_account_opening_tuple(ba.account, ob_map, has_carried)
        else:
            open_bal = Decimal(str(ba.opening_balance or "0.00"))
            open_t = ba.opening_balance_type or "DR"
        open_dr = open_bal if open_t == "DR" else Decimal("0.00")
        open_cr = open_bal if open_t == "CR" else Decimal("0.00")

        # If date range given, prior transactions adjust opening balance
        if from_date:
            p_dr = sum(prior_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00")))[0] for tid in target_account_ids)
            p_cr = sum(prior_batch_data.get(tid, (Decimal("0.00"), Decimal("0.00")))[1] for tid in target_account_ids)
            effective_open = (open_dr + p_dr) - (open_cr + p_cr)
            if effective_open >= Decimal("0.00"):
                open_bal = effective_open
                open_type = "DR"
            else:
                open_bal = abs(effective_open)
                open_type = "CR"
            open_dr = open_bal if open_type == "DR" else Decimal("0.00")
            open_cr = open_bal if open_type == "CR" else Decimal("0.00")
        else:
            open_type = open_t

        net = (open_dr + tot_dr) - (open_cr + tot_cr)
        if net >= Decimal("0.00"):
            cur_bal = net
            bal_type = "DR"
        else:
            cur_bal = abs(net)
            bal_type = "CR"

        last4 = ba.account_number[-4:] if len(ba.account_number) >= 4 else ba.account_number
        masked = f"XXXX{last4}"

        items.append(
            schemas.CompanyBankAccountLedgerListItem(
                id=ba.id,
                bank_name=ba.bank_name,
                account_number=ba.account_number,
                account_number_masked=masked,
                account_type=ba.account_type,
                ifsc_code=ba.ifsc_code,
                branch_name=ba.branch_name,
                issuing_office_id=ba.issuing_office_id,
                issuing_office_name=ba.issuing_office.name if ba.issuing_office else "N/A",
                issuing_office_code=ba.issuing_office.code if ba.issuing_office else None,
                opening_balance=open_bal,
                opening_balance_type=open_type,
                total_debit=tot_dr,
                total_credit=tot_cr,
                current_balance=cur_bal,
                balance_type=bal_type,
                status="Active" if ba.is_active else "Inactive",
                is_default=ba.is_default,
                is_active=ba.is_active,
                ledger_id=ba.account_id,
                ledger_name=ba.ledger_name,
                transaction_count=tx_cnt or 0,
                last_transaction_date=last_dt,
            )
        )

    return items


async def list_cash_account_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> List[schemas.CashAccountLedgerListItem]:
    """Fetch Cash-in-hand and Petty Cash ledgers separately from Bank Accounts."""
    stmt = (
        select(Account)
        .options(
            raiseload("*"),
            selectinload(Account.group).options(
                raiseload("*"),
                selectinload(GroupInPrimary.primary_group).options(raiseload("*")),
            ),
            selectinload(Account.subgroup).options(raiseload("*")),
        )
        .join(Account.group)
        .where(
            or_(
                GroupInPrimary.code == "CASH",
                Account.code.in_(["ACC_CASH", "CASH", "ACC_PETTY_CASH"]),
            )
        )
        .order_by(Account.id.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    if is_active is not None:
        stmt = stmt.where(Account.is_active == is_active)
    if search:
        s = f"%{search.strip()}%"
        stmt = stmt.where(or_(Account.name.ilike(s), Account.code.ilike(s)))

    accounts = list((await session.execute(stmt)).scalars().all())
    office_ids = {a.issuing_office_id for a in accounts if a.issuing_office_id}
    office_name_map: Dict[int, str] = {}
    if office_ids:
        br_rows = (await session.execute(select(Branch.id, Branch.name).where(Branch.id.in_(list(office_ids))))).all()
        office_name_map = {r.id: r.name for r in br_rows}
    _, _, has_carried, fy_start, ob_map = await get_fy_opening_snapshot(session, None, office_id=office_id)

    cash_ids = [a.id for a in accounts]
    tx_map: Dict[int, Tuple[Decimal, Decimal, int, Any]] = {}
    if cash_ids:
        tx_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
                func.max(LedgerEntry.entry_date),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(cash_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
            .group_by(LedgerEntry.account_id)
        )
        if office_id is not None:
            tx_q = tx_q.where(Voucher.issuing_office_id == office_id)
        if has_carried and fy_start:
            tx_q = tx_q.where(LedgerEntry.entry_date >= fy_start)
        tx_map = {
            r[0]: (Decimal(str(r[1] or "0.00")), Decimal(str(r[2] or "0.00")), int(r[3] or 0), r[4])
            for r in (await session.execute(tx_q)).all()
        }

    items: List[schemas.CashAccountLedgerListItem] = []
    for acc in accounts:
        open_bal, open_type = resolve_account_opening_tuple(acc, ob_map, has_carried, office_id=acc.issuing_office_id)
        tot_dr, tot_cr, tx_cnt, last_dt = tx_map.get(acc.id, (Decimal("0.00"), Decimal("0.00"), 0, None))
        open_dr = open_bal if open_type == "DR" else Decimal("0.00")
        open_cr = open_bal if open_type == "CR" else Decimal("0.00")
        net = (open_dr + tot_dr) - (open_cr + tot_cr)
        if net > Decimal("0.00"):
            cur_bal, bal_type = net, "DR"
        elif net < Decimal("0.00"):
            cur_bal, bal_type = abs(net), "CR"
        else:
            cur_bal, bal_type = Decimal("0.00"), "DR"

        items.append(
            schemas.CashAccountLedgerListItem(
                id=acc.id,
                name=acc.name,
                code=acc.code,
                primary_group_name=acc.group.primary_group.name if acc.group and acc.group.primary_group else "Assets",
                primary_group_code=acc.group.primary_group.code if acc.group and acc.group.primary_group else "ASSET",
                group_name=acc.group.name if acc.group else "Cash-in-hand",
                group_code=acc.group.code if acc.group else "CASH",
                subgroup_name=acc.subgroup.name if acc.subgroup else None,
                subgroup_code=acc.subgroup.code if acc.subgroup else None,
                issuing_office_id=acc.issuing_office_id,
                issuing_office_name=office_name_map.get(acc.issuing_office_id) if acc.issuing_office_id else None,
                opening_balance=open_bal,
                opening_balance_type=open_type or "DR",
                total_debit=tot_dr,
                total_credit=tot_cr,
                current_balance=cur_bal,
                balance_type=bal_type,
                is_active=acc.is_active,
                last_transaction_date=last_dt,
                transaction_count=tx_cnt,
            )
        )
    return items


async def get_company_bank_account_ledger_detail(
    session: AsyncSession,
    bank_account_id: Optional[int] = None,
    account_id: Optional[int] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
    office_id: Optional[int] = None,
) -> schemas.DetailedLedgerResponse:
    ba: Optional[CompanyBankAccount] = None
    if bank_account_id:
        stmt = (
            select(CompanyBankAccount)
            .options(
                selectinload(CompanyBankAccount.issuing_office),
                selectinload(CompanyBankAccount.account),
            )
            .where(CompanyBankAccount.id == bank_account_id)
        )
        ba = (await session.execute(stmt)).scalar_one_or_none()
    elif account_id:
        stmt = (
            select(CompanyBankAccount)
            .options(
                selectinload(CompanyBankAccount.issuing_office),
                selectinload(CompanyBankAccount.account),
            )
            .where(CompanyBankAccount.account_id == account_id)
        )
        ba = (await session.execute(stmt)).scalar_one_or_none()
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="bank_account_id or account_id is required.")

    if not ba:
        account = await session.get(Account, account_id or (ba.account_id if ba else None))
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bank Account not found.")
        acc_id = account.id
        ledger_name = account.name
        bank_name = account.name
        acc_num = account.code
        office_name = "Company Operating"
        is_default = False
        is_active = account.is_active
        init_open = Decimal(str(account.opening_balance or "0.00"))
        init_open_type = account.opening_balance_type
        ifsc = ""
        acc_type = "Current"
        br_name = ""
    else:
        if not is_admin and user_office_ids is not None and ba.issuing_office_id not in user_office_ids:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
        acc_id = ba.account_id
        ledger_name = ba.ledger_name
        bank_name = ba.bank_name
        acc_num = ba.account_number
        office_name = ba.issuing_office.name if ba.issuing_office else "N/A"
        is_default = ba.is_default
        is_active = ba.is_active
        init_open = Decimal(str(ba.opening_balance or "0.00"))
        init_open_type = ba.opening_balance_type
        ifsc = ba.ifsc_code
        acc_type = ba.account_type
        br_name = ba.branch_name or ""

    ba_office_id = ba.issuing_office_id if ba else account.issuing_office_id
    eff_scope_office_id = office_id if office_id is not None else None
    _, _, g_has_carried, g_fy_start, g_ob_map = await get_fy_opening_snapshot(
        session, derive_financial_year(from_date or to_date), office_id=eff_scope_office_id
    )
    if ba and ba.account:
        init_open, init_open_type = resolve_account_opening_tuple(
            ba.account, g_ob_map, g_has_carried, office_id=ba_office_id
        )
    elif not ba:
        init_open, init_open_type = resolve_account_opening_tuple(
            account, g_ob_map, g_has_carried, office_id=ba_office_id
        )

    cash_q = select(Account).where(
        or_(Account.code == "ACC_CASH", Account.code == "CASH", Account.name.ilike("%Cash-in-hand%"))
    )
    if ba_office_id is not None:
        cash_q = cash_q.where(Account.issuing_office_id == ba_office_id)
    cash_acc = (await session.execute(cash_q.order_by(Account.id.asc()).limit(1))).scalar_one_or_none()

    is_cash_detail = (
        (acc_type or "").upper() == "CASH" or
        (cash_acc and acc_id == cash_acc.id)
    )
    target_acc_ids = [acc_id]
    if is_cash_detail and cash_acc and cash_acc.id not in target_acc_ids:
        target_acc_ids.append(cash_acc.id)

    init_dr = init_open if init_open_type == "DR" else Decimal("0.00")
    init_cr = init_open if init_open_type == "CR" else Decimal("0.00")

    if from_date and (not g_has_carried or not g_fy_start or from_date > g_fy_start):
        prior_stmt = (
            select(
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(target_acc_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
                LedgerEntry.entry_date < from_date,
            )
        )
        if g_has_carried and g_fy_start:
            prior_stmt = prior_stmt.where(LedgerEntry.entry_date >= g_fy_start)
        if eff_scope_office_id is not None:
            prior_stmt = prior_stmt.where(Voucher.issuing_office_id == eff_scope_office_id)
        p_dr, p_cr = (await session.execute(prior_stmt)).one()
        eff_dr = init_dr + p_dr
        eff_cr = init_cr + p_cr
    else:
        eff_dr = init_dr
        eff_cr = init_cr

    if eff_dr >= eff_cr:
        opening_balance = eff_dr - eff_cr
        opening_balance_type = "DR"
    else:
        opening_balance = eff_cr - eff_dr
        opening_balance_type = "CR"

    tx_stmt = (
        select(LedgerEntry)
        .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
        .options(
            selectinload(LedgerEntry.voucher).selectinload(Voucher.issuing_office),
            selectinload(LedgerEntry.voucher).selectinload(Voucher.lr),
        )
        .where(
            LedgerEntry.account_id.in_(target_acc_ids),
            LedgerEntry.is_reversal == False,
        )
    )
    if eff_scope_office_id is not None:
        tx_stmt = tx_stmt.where(Voucher.issuing_office_id == eff_scope_office_id)
    g_eff_from = max(from_date, g_fy_start) if (g_has_carried and g_fy_start and from_date) else (g_fy_start if (g_has_carried and g_fy_start) else from_date)
    if g_eff_from:
        tx_stmt = tx_stmt.where(LedgerEntry.entry_date >= g_eff_from)
    if to_date:
        tx_stmt = tx_stmt.where(LedgerEntry.entry_date <= to_date)

    tx_stmt = tx_stmt.order_by(LedgerEntry.entry_date.asc(), LedgerEntry.id.asc())
    entries = (await session.execute(tx_stmt)).scalars().all()

    current_running = opening_balance if opening_balance_type == "DR" else -opening_balance
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    transactions: List[schemas.LedgerTransaction] = []

    for entry in entries:
        v = entry.voucher
        if v and v.is_void:
            continue

        dr = Decimal(str(entry.debit_amount or "0.00"))
        cr = Decimal(str(entry.credit_amount or "0.00"))
        total_debit += dr
        total_credit += cr

        current_running += (dr - cr)
        bal_type = "DR" if current_running >= Decimal("0.00") else "CR"

        part = entry.narration
        if not part and v:
            part = v.narration or f"{v.voucher_type.replace('_', ' ').title()} - {v.voucher_number}"
        if not part:
            part = "Bank Transaction"

        v_num = v.voucher_number if v else f"TX-{entry.id}"
        v_type = v.voucher_type if v else "LEDGER_ENTRY"
        ref_no = v.reference_number if v else None
        v_id = v.id if v else entry.voucher_id

        if entry.is_cleared is True:
            entry_status = "CLEARED"
        elif entry.is_cleared is False:
            entry_status = "PENDING" if (v and v.payment_status == "PENDING") else "UNCLEARED"
        else:
            entry_status = "PENDING" if (v and v.payment_status == "PENDING") else "CLEARED"

        transactions.append(
            schemas.LedgerTransaction(
                id=entry.id,
                entry_date=entry.entry_date,
                voucher_id=v_id,
                voucher_number=v_num,
                voucher_type=v_type,
                reference_number=ref_no,
                particulars=part,
                debit_amount=dr,
                credit_amount=cr,
                running_balance=abs(current_running),
                balance_type=bal_type,
                status=entry_status,
            )
        )

    if search:
        s_term = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_term in t.voucher_number.lower()
            or (t.reference_number and s_term in t.reference_number.lower())
            or (t.particulars and s_term in t.particulars.lower())
        ]

    if current_running >= Decimal("0.00"):
        closing_balance = current_running
        closing_balance_type = "DR"
    else:
        closing_balance = abs(current_running)
        closing_balance_type = "CR"

    last4 = acc_num[-4:] if len(acc_num) >= 4 else acc_num
    masked = f"XXXX{last4}"

    party_details = schemas.PartyDetails(
        id=ba.id if ba else acc_id,
        name=ledger_name,
        code=acc_num,
        bank_name=bank_name,
        account_number=acc_num if is_admin else None,
        account_number_masked=masked,
        account_type=acc_type,
        ifsc_code=ifsc,
        branch_name=br_name,
        issuing_office_name=office_name,
        is_default=is_default,
        is_active=is_active,
    )

    return schemas.DetailedLedgerResponse(
        category="COMPANY_BANK_ACCOUNT",
        party=party_details,
        from_date=from_date,
        to_date=to_date,
        opening_balance=opening_balance,
        opening_balance_type=opening_balance_type,
        total_debit=total_debit,
        total_credit=total_credit,
        closing_balance=closing_balance,
        closing_balance_type=closing_balance_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 6. Company Vehicles Master Ledger Listing & Detailed Statement
# ------------------------------------------------------------------------------

async def list_company_vehicle_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> List[schemas.CompanyVehicleLedgerListItem]:
    """
    Fetch all Company-owned vehicles from Company Vehicle Master and compute
    their Fixed Asset capitalization (DR), depreciation/credits (CR),
    current asset book value (WDV), and connected operational trip expenses
    (Fuel, Toll/FASTag, Maintenance) per Indian Transport Accounting Standards.
    Ensures every company vehicle has a dedicated leaf ledger account bound to:
    - Primary Group: Assets (ASSET - Debit)
    - Group in Primary: Fixed Assets (FA)
    - Subgroup in Group: Heavy Commercial Vehicles (FA_HEAVY_VEHICLES) or Company Fleet (FA_COMPANY_VEHICLES)
    """
    stmt = (
        select(CompanyVehicle)
        .options(
            selectinload(CompanyVehicle.default_driver),
        )
        .order_by(CompanyVehicle.vehicle_number.asc())
    )
    if office_id is not None:
        stmt = stmt.where(CompanyVehicle.issuing_office_id == office_id)

    if is_active is not None:
        stmt = stmt.where(CompanyVehicle.is_active == is_active)

    if vehicle_type:
        stmt = stmt.where(CompanyVehicle.vehicle_type == vehicle_type)

    if search:
        s = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                CompanyVehicle.vehicle_number.ilike(s),
                CompanyVehicle.vehicle_type.ilike(s),
                CompanyVehicle.chassis_number.ilike(s),
                CompanyVehicle.engine_number.ilike(s),
            )
        )

    res = await session.execute(stmt)
    vehicles = list(res.scalars().all())

    # Map accounts linked to company vehicles (mirrors billing clients, vendors, drivers)
    acc_stmt = (
        select(Account)
        .options(
            selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
            selectinload(Account.subgroup),
        )
        .where(Account.company_vehicle_id.is_not(None))
    )
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_res = await session.execute(acc_stmt)
    acc_map = {acc.company_vehicle_id: acc for acc in acc_res.scalars().all()}

    # Ensure accounts exist
    for v in vehicles:
        if v.id not in acc_map and not getattr(v, "account", None):
            acc = await get_or_create_party_account(
                session,
                party_type="COMPANY_VEHICLE",
                party_id=v.id,
                party_name=v.vehicle_number,
                party_code=f"VEH_{v.id:04d}",
                office_id=getattr(v, "issuing_office_id", None) or office_id,
            )
            acc_map[v.id] = acc

    # Batch query LedgerEntry totals for all vehicle accounts (1 query instead of N)
    all_acc_ids = [acc.id for acc in acc_map.values() if acc and acc.id]
    le_batch_data = {}
    if all_acc_ids:
        le_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
                func.max(LedgerEntry.entry_date),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(all_acc_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
        )
        if office_id is not None:
            le_q = le_q.where(Voucher.issuing_office_id == office_id)
        le_q = le_q.group_by(LedgerEntry.account_id)
        for row in (await session.execute(le_q)).all():
            le_batch_data[row[0]] = (row[1], row[2], row[3], row[4])

    # Batch query TripExpense totals for all vehicles (1 query instead of N)
    veh_numbers = [v.vehicle_number for v in vehicles if v.vehicle_number]
    exp_batch_data = defaultdict(dict)
    if veh_numbers:
        exp_q = select(
            TripExpense.vehicle_number,
            TripExpense.expense_category,
            func.coalesce(func.sum(TripExpense.amount), Decimal("0.00")),
        ).where(
            TripExpense.vehicle_number.in_(veh_numbers),
            TripExpense.status == "APPROVED",
            TripExpense.is_void == False,
        )
        if office_id is not None:
            exp_q = exp_q.where(TripExpense.issuing_office_id == office_id)
        exp_q = exp_q.group_by(TripExpense.vehicle_number, TripExpense.expense_category)
        for row in (await session.execute(exp_q)).all():
            exp_batch_data[row[0]][row[1]] = row[2]

        # Include posted dedicated FastagExpense vouchers in vehicle toll total
        from app.tenant_db.models import FastagExpense
        fe_q = select(
            FastagExpense.vehicle_number,
            func.coalesce(func.sum(FastagExpense.amount), Decimal("0.00")),
        ).where(
            FastagExpense.vehicle_number.in_(veh_numbers),
            FastagExpense.is_void == False,
            FastagExpense.trip_expense_id.is_(None),
        )
        if office_id is not None:
            fe_q = fe_q.where(FastagExpense.issuing_office_id == office_id)
        fe_q = fe_q.group_by(FastagExpense.vehicle_number)
        for row in (await session.execute(fe_q)).all():
            exp_batch_data[row[0]]["TOLL"] = exp_batch_data[row[0]].get("TOLL", Decimal("0.00")) + Decimal(str(row[1] or "0.00"))

    # Batch query LR trip counts for all vehicles (1 query instead of N)
    lr_cnt_data = {}
    if veh_numbers:
        lr_q = select(
            LR.vehicle_number,
            func.count(LR.id),
        ).where(
            LR.vehicle_number.in_(veh_numbers)
        )
        if office_id is not None:
            lr_q = lr_q.where(LR.issuing_office_id == office_id)
        lr_q = lr_q.group_by(LR.vehicle_number)
        for row in (await session.execute(lr_q)).all():
            lr_cnt_data[row[0]] = row[1]

    items: List[schemas.CompanyVehicleLedgerListItem] = []
    for v in vehicles:
        acc = acc_map.get(v.id) or getattr(v, "account", None)

        open_bal = Decimal(str(acc.opening_balance or "0.00")) if acc else Decimal("0.00")
        open_dr = open_bal if (acc and acc.opening_balance_type == "DR") else Decimal("0.00")
        open_cr = open_bal if (acc and acc.opening_balance_type == "CR") else Decimal("0.00")

        tot_dr = Decimal("0.00")
        tot_cr = Decimal("0.00")
        tx_cnt = 0
        last_dt = None
        if acc and acc.id in le_batch_data:
            tot_dr, tot_cr, tx_cnt, last_dt = le_batch_data[acc.id]

        net = (open_dr + tot_dr) - (open_cr + tot_cr)
        if net >= Decimal("0.00"):
            cur_bal = net
            bal_type = "DR"
        else:
            cur_bal = abs(net)
            bal_type = "CR"

        exp_map = exp_batch_data.get(v.vehicle_number, {})
        diesel_exp = exp_map.get("DIESEL", Decimal("0.00"))
        toll_exp = exp_map.get("TOLL", Decimal("0.00"))
        maint_exp = exp_map.get("MAINTENANCE", Decimal("0.00"))
        other_exp = sum(amt for cat, amt in exp_map.items() if cat not in ("DIESEL", "TOLL", "MAINTENANCE"))
        total_op_exp = diesel_exp + toll_exp + maint_exp + other_exp

        trips_cnt = lr_cnt_data.get(v.vehicle_number, 0)

        sg_name = acc.subgroup.name if (acc and acc.subgroup) else "Company Owned Fleet Vehicles"
        sg_code = acc.subgroup.code if (acc and acc.subgroup) else "FA_COMPANY_VEHICLES"
        g_name = acc.group.name if (acc and acc.group) else "Fixed Assets"
        g_code = acc.group.code if (acc and acc.group) else "FA"
        pg_name = acc.group.primary_group.name if (acc and acc.group and acc.group.primary_group) else "Assets"
        pg_code = acc.group.primary_group.code if (acc and acc.group and acc.group.primary_group) else "ASSET"

        items.append(
            schemas.CompanyVehicleLedgerListItem(
                id=v.id,
                vehicle_number=v.vehicle_number,
                vehicle_type=v.vehicle_type,
                capacity_mt=Decimal(str(v.capacity_mt or "0.000")),
                chassis_number=v.chassis_number,
                engine_number=v.engine_number,
                registration_date=v.registration_date,
                insurance_expiry=v.insurance_expiry,
                fitness_expiry=v.fitness_expiry,
                national_permit_expiry=v.national_permit_expiry,
                default_driver_id=v.default_driver_id,
                default_driver_name=v.default_driver.name if v.default_driver else None,
                current_odometer_km=v.current_odometer_km or 0,
                is_active=v.is_active,
                status="Active" if v.is_active else "Inactive",
                primary_group_code=pg_code,
                primary_group_name=pg_name,
                group_code=g_code,
                group_name=g_name,
                subgroup_code=sg_code,
                subgroup_name=sg_name,
                ledger_id=acc.id if acc else None,
                ledger_name=acc.name if acc else f"Vehicle - {v.vehicle_number}",
                ledger_code=acc.code if acc else f"VEH_{v.id:04d}",
                opening_balance=open_bal,
                opening_balance_type="DR",
                total_debit=tot_dr,
                total_credit=tot_cr,
                current_balance=cur_bal,
                balance_type=bal_type,
                total_diesel_expense=diesel_exp,
                total_toll_expense=toll_exp,
                total_maintenance_expense=maint_exp,
                total_other_trip_expenses=other_exp,
                total_operational_expense=total_op_exp,
                total_trips_count=trips_cnt,
                transaction_count=tx_cnt or 0,
                last_transaction_date=last_dt,
            )
        )

    return items


async def get_company_vehicle_ledger_detail(
    session: AsyncSession,
    vehicle_id: int,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    search: Optional[str] = None,
    tx_type: Optional[str] = None,
    office_id: Optional[int] = None,
) -> schemas.DetailedLedgerResponse:
    """
    Detailed ledger statement for a Company Vehicle:
    - Primary Group: Assets (ASSET)
    - Group in Primary: Fixed Assets (FA)
    - Subgroup in Group: Heavy Commercial Vehicles (HCV) / Fleet Vehicles
    Shows capital asset additions, depreciation entries, and connected trip operational vouchers.
    """
    v = await session.get(CompanyVehicle, vehicle_id)
    if not v:
        raise HTTPException(status_code=404, detail="Company vehicle not found.")
    if office_id is not None and v.issuing_office_id != office_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Company vehicle belongs to another issuing office.")

    acc = await get_or_create_party_account(
        session,
        party_type="COMPANY_VEHICLE",
        party_id=v.id,
        party_name=v.vehicle_number,
        party_code=f"VEH_{v.id:04d}",
        office_id=getattr(v, "issuing_office_id", None) or office_id,
    )

    acc_stmt = (
        select(Account)
        .options(
            selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
            selectinload(Account.subgroup),
        )
        .where(Account.id == acc.id)
    )
    acc = (await session.execute(acc_stmt)).scalar_one()

    open_bal = Decimal(str(acc.opening_balance or "0.00"))
    open_dr = open_bal if acc.opening_balance_type == "DR" else Decimal("0.00")
    open_cr = open_bal if acc.opening_balance_type == "CR" else Decimal("0.00")

    veh_office_id = v.issuing_office_id if v.issuing_office_id is not None else office_id
    if from_date:
        prior_q = (
            select(
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id == acc.id,
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
                LedgerEntry.entry_date < from_date,
            )
        )
        if veh_office_id is not None:
            prior_q = prior_q.where(Voucher.issuing_office_id == veh_office_id)
        p_dr, p_cr = (await session.execute(prior_q)).one()
        eff_open = (open_dr + p_dr) - (open_cr + p_cr)
        if eff_open >= Decimal("0.00"):
            open_bal = eff_open
            open_type = "DR"
        else:
            open_bal = abs(eff_open)
            open_type = "CR"
    else:
        open_type = acc.opening_balance_type

    le_stmt = (
        select(LedgerEntry)
        .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
        .options(selectinload(LedgerEntry.voucher))
        .where(
            LedgerEntry.account_id == acc.id,
            LedgerEntry.is_reversal == False,
            Voucher.is_void == False,
        )
        .order_by(LedgerEntry.entry_date.asc(), LedgerEntry.id.asc())
    )
    if veh_office_id is not None:
        le_stmt = le_stmt.where(Voucher.issuing_office_id == veh_office_id)
    if from_date:
        le_stmt = le_stmt.where(LedgerEntry.entry_date >= from_date)
    if to_date:
        le_stmt = le_stmt.where(LedgerEntry.entry_date <= to_date)

    entries = list((await session.execute(le_stmt)).scalars().all())

    te_stmt = (
        select(TripExpense)
        .options(selectinload(TripExpense.lr), selectinload(TripExpense.driver))
        .where(
            TripExpense.vehicle_number == v.vehicle_number,
            TripExpense.is_void == False,
            TripExpense.status != "REJECTED",
        )
        .order_by(TripExpense.expense_date.asc(), TripExpense.id.asc())
    )
    if veh_office_id is not None:
        te_stmt = te_stmt.where(TripExpense.issuing_office_id == veh_office_id)
    if from_date:
        te_stmt = te_stmt.where(TripExpense.expense_date >= from_date)
    if to_date:
        te_stmt = te_stmt.where(TripExpense.expense_date <= to_date)
    trip_expenses = list((await session.execute(te_stmt)).scalars().all())

    running = open_bal if open_type == "DR" else -open_bal
    transactions: List[schemas.LedgerTransaction] = []
    tot_dr = Decimal("0.00")
    tot_cr = Decimal("0.00")

    for entry in entries:
        dr = Decimal(str(entry.debit_amount or "0.00"))
        cr = Decimal(str(entry.credit_amount or "0.00"))
        running += (dr - cr)
        tot_dr += dr
        tot_cr += cr

        v_type = entry.voucher.voucher_type if entry.voucher else "JOURNAL_VOUCHER"
        v_num = entry.voucher.voucher_number if entry.voucher else f"TX_{entry.id}"
        particulars = entry.narration or (entry.voucher.narration if entry.voucher else f"Asset Entry: {acc.name}")

        transactions.append(
            schemas.LedgerTransaction(
                id=entry.id,
                entry_date=entry.entry_date,
                voucher_id=entry.voucher_id,
                voucher_number=v_num,
                voucher_type=v_type,
                reference_number=entry.voucher.reference_number if entry.voucher else None,
                particulars=particulars,
                debit_amount=dr,
                credit_amount=cr,
                running_balance=abs(running),
                balance_type="DR" if running >= Decimal("0.00") else "CR",
                status="POSTED",
                is_void=entry.voucher.is_void if entry.voucher else False,
                is_reversal=entry.is_reversal,
                source_type="VOUCHER",
                source_id=entry.voucher_id,
            )
        )

    for te in trip_expenses:
        amt = Decimal(str(te.amount or "0.00"))
        transactions.append(
            schemas.LedgerTransaction(
                id=f"TE_{te.id}",
                entry_date=te.expense_date,
                voucher_id=None,
                voucher_number=te.expense_number,
                voucher_type=f"EXP_{te.expense_category}",
                reference_number=te.receipt_number or (te.lr.lr_number if te.lr else None),
                particulars=f"Trip Expense: {te.expense_category} ({te.payment_mode}) - {te.remarks or 'Vehicle en-route operational expense'}",
                debit_amount=amt,
                credit_amount=Decimal("0.00"),
                running_balance=abs(running),
                balance_type="DR" if running >= Decimal("0.00") else "CR",
                status=te.status,
                is_void=False,
                is_reversal=False,
                source_type="TRIP_EXPENSE",
                source_id=te.id,
            )
        )

    from app.tenant_db.models import FastagExpense
    fe_stmt = select(FastagExpense).where(
        FastagExpense.vehicle_number == v.vehicle_number,
        FastagExpense.is_void == False,
        FastagExpense.trip_expense_id.is_(None),
    )
    if office_id is not None:
        fe_stmt = fe_stmt.where(FastagExpense.issuing_office_id == office_id)
    if from_date:
        fe_stmt = fe_stmt.where(FastagExpense.expense_date >= from_date)
    if to_date:
        fe_stmt = fe_stmt.where(FastagExpense.expense_date <= to_date)
    for fe in (await session.execute(fe_stmt.order_by(FastagExpense.expense_date))).scalars().all():
        amt = Decimal(str(fe.amount or "0.00"))
        transactions.append(
            schemas.LedgerTransaction(
                id=f"FE_{fe.id}",
                entry_date=fe.expense_date,
                voucher_id=fe.voucher_id,
                voucher_number=fe.expense_number,
                voucher_type="EXP_TOLL",
                reference_number=fe.from_location or fe.trip_no,
                particulars=f"FASTag Toll: {fe.from_location or '-'} - {fe.remarks or 'FASTag toll expense'}",
                debit_amount=amt,
                credit_amount=Decimal("0.00"),
                running_balance=abs(running),
                balance_type="DR" if running >= Decimal("0.00") else "CR",
                status=fe.status,
                is_void=False,
                is_reversal=False,
                source_type="FASTAG_EXPENSE",
                source_id=fe.id,
            )
        )

    if search:
        s_lower = search.strip().lower()
        transactions = [
            t for t in transactions
            if s_lower in t.voucher_number.lower()
            or s_lower in t.particulars.lower()
            or (t.reference_number and s_lower in t.reference_number.lower())
        ]

    if tx_type and tx_type != "ALL":
        transactions = [t for t in transactions if t.voucher_type == tx_type]

    transactions.sort(key=lambda t: (t.entry_date, str(t.id)))

    net_close = (open_dr + tot_dr) - (open_cr + tot_cr)
    if net_close >= Decimal("0.00"):
        close_bal = net_close
        close_type = "DR"
    else:
        close_bal = abs(net_close)
        close_type = "CR"

    driver_name = v.default_driver.name if v.default_driver else None

    party_info = schemas.PartyDetails(
        id=v.id,
        name=acc.name,
        code=acc.code,
        vehicle_number=v.vehicle_number,
        vehicle_type=v.vehicle_type,
        capacity_mt=Decimal(str(v.capacity_mt or "0.000")),
        chassis_number=v.chassis_number,
        engine_number=v.engine_number,
        registration_date=v.registration_date,
        insurance_expiry=v.insurance_expiry,
        fitness_expiry=v.fitness_expiry,
        national_permit_expiry=v.national_permit_expiry,
        current_odometer_km=v.current_odometer_km or 0,
        driver_name=driver_name,
        is_active=v.is_active,
        group_name=acc.group.name if acc.group else "Fixed Assets",
        subgroup_name=acc.subgroup.name if acc.subgroup else "Company Owned Fleet Vehicles",
        primary_group_name=acc.group.primary_group.name if (acc.group and acc.group.primary_group) else "Assets",
    )

    return schemas.DetailedLedgerResponse(
        category="COMPANY_VEHICLE",
        party=party_info,
        from_date=from_date,
        to_date=to_date,
        opening_balance=open_bal,
        opening_balance_type=open_type,
        total_debit=tot_dr,
        total_credit=tot_cr,
        closing_balance=close_bal,
        closing_balance_type=close_type,
        total_transactions=len(transactions),
        transactions=transactions,
    )


# ------------------------------------------------------------------------------
# 8. Vehicle FASTag Ledgers (Auto-provisioned per Company Vehicle + Manual)
# ------------------------------------------------------------------------------

def _serialize_fastag_ledger_item(
    acc: Account,
    tot_dr: Decimal,
    tot_cr: Decimal,
    tx_cnt: int,
    last_dt: Optional[date],
) -> schemas.VehicleFastagLedgerListItem:
    open_bal = Decimal(str(acc.opening_balance or "0.00"))
    open_type = (acc.opening_balance_type or "DR").upper()
    open_dr = open_bal if open_type == "DR" else Decimal("0.00")
    open_cr = open_bal if open_type == "CR" else Decimal("0.00")

    net = (open_dr + tot_dr) - (open_cr + tot_cr)
    if net > Decimal("0.00"):
        cur_bal = net
        bal_type = "DR"
    elif net < Decimal("0.00"):
        cur_bal = abs(net)
        bal_type = "CR"
    else:
        cur_bal = Decimal("0.00")
        bal_type = "NIL"

    grp = acc.group
    subgrp = acc.subgroup
    pg = grp.primary_group if grp else None
    veh = getattr(acc, "fastag_vehicle", None)

    return schemas.VehicleFastagLedgerListItem(
        id=acc.id,
        name=acc.name,
        code=acc.code,
        ledger_type=getattr(acc, "ledger_type", None) or VEHICLE_FASTAG_LEDGER_TYPE,
        source_type="DEFAULT" if getattr(acc, "fastag_vehicle_id", None) else "MANUAL",
        company_vehicle_id=getattr(acc, "fastag_vehicle_id", None),
        vehicle_number=veh.vehicle_number if veh else None,
        vehicle_type=veh.vehicle_type if veh else None,
        primary_group_id=pg.id if pg else None,
        primary_group_code=pg.code if pg else "ASSET",
        primary_group_name=pg.name if pg else "Assets",
        group_id=grp.id if grp else None,
        group_code=grp.code if grp else "CA",
        group_name=grp.name if grp else "Current Assets",
        subgroup_id=subgrp.id if subgrp else None,
        subgroup_code=subgrp.code if subgrp else "CA_FASTAG_WALLET",
        subgroup_name=subgrp.name if subgrp else "Vehicle FASTag Wallets",
        opening_balance=open_bal,
        opening_balance_type=open_type,
        total_debit=tot_dr,
        total_credit=tot_cr,
        current_balance=cur_bal,
        balance_type=bal_type,
        is_active=bool(acc.is_active),
        transaction_count=tx_cnt or 0,
        last_transaction_date=last_dt,
    )


async def _ensure_all_company_vehicle_fastag_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
) -> None:
    """Ensure every existing CompanyVehicle has its default 'Fastag {vehicle_number}' ledger."""
    v_stmt = select(CompanyVehicle).order_by(CompanyVehicle.id.asc())
    if office_id is not None:
        v_stmt = v_stmt.where(CompanyVehicle.issuing_office_id == office_id)
    vehicles = (await session.execute(v_stmt)).scalars().all()
    if not vehicles:
        return

    existing_stmt = select(Account.fastag_vehicle_id).where(Account.fastag_vehicle_id.is_not(None))
    if office_id is not None:
        existing_stmt = existing_stmt.where(Account.issuing_office_id == office_id)
    existing_ids = set((await session.execute(existing_stmt)).scalars().all())
    created_any = False
    for veh in vehicles:
        if veh.id not in existing_ids:
            await get_or_create_party_account(
                session,
                party_type="VEHICLE_FASTAG",
                party_id=veh.id,
                party_name=veh.vehicle_number,
                party_code=f"FTAG_{veh.id:04d}",
                office_id=veh.issuing_office_id,
            )
            created_any = True
    if created_any:
        await session.commit()


async def list_vehicle_fastag_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> List[schemas.VehicleFastagLedgerListItem]:
    """
    List all Vehicle FASTag Ledgers (both auto-created per Company Vehicle as 'Fastag {vehicle_number}'
    and manually created FASTag ledgers), with live balances and 3-tier Misc hierarchy.
    """
    await _ensure_all_company_vehicle_fastag_ledgers(session, office_id=office_id)

    stmt = (
        select(Account)
        .options(
            selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
            selectinload(Account.subgroup),
            selectinload(Account.fastag_vehicle),
        )
        .where(
            or_(
                Account.ledger_type == VEHICLE_FASTAG_LEDGER_TYPE,
                Account.fastag_vehicle_id.is_not(None),
                Account.subgroup.has(SubgroupInGroup.code == "CA_FASTAG_WALLET"),
            )
        )
        .order_by(Account.name.asc(), Account.id.asc())
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    if is_active is not None:
        stmt = stmt.where(Account.is_active == is_active)

    accounts = list((await session.execute(stmt)).scalars().all())
    if search:
        s_lower = search.strip().lower()
        accounts = [
            a for a in accounts
            if s_lower in (a.name or "").lower()
            or s_lower in (a.code or "").lower()
            or (getattr(a, "fastag_vehicle", None) and s_lower in (a.fastag_vehicle.vehicle_number or "").lower())
        ]

    acc_ids = [a.id for a in accounts]
    le_batch: Dict[int, Tuple[Decimal, Decimal, int, Optional[date]]] = {}
    if acc_ids:
        le_q = (
            select(
                LedgerEntry.account_id,
                func.coalesce(func.sum(LedgerEntry.debit_amount), Decimal("0.00")),
                func.coalesce(func.sum(LedgerEntry.credit_amount), Decimal("0.00")),
                func.count(LedgerEntry.id),
                func.max(LedgerEntry.entry_date),
            )
            .join(LedgerEntry.voucher)
            .where(
                LedgerEntry.account_id.in_(acc_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
            .group_by(LedgerEntry.account_id)
        )
        if office_id is not None:
            le_q = le_q.where(Voucher.issuing_office_id == office_id)
        for row in (await session.execute(le_q)).all():
            le_batch[row[0]] = (
                Decimal(str(row[1] or "0.00")),
                Decimal(str(row[2] or "0.00")),
                int(row[3] or 0),
                row[4],
            )

    items: List[schemas.VehicleFastagLedgerListItem] = []
    for acc in accounts:
        tot_dr, tot_cr, tx_cnt, last_dt = le_batch.get(acc.id, (Decimal("0.00"), Decimal("0.00"), 0, None))
        items.append(_serialize_fastag_ledger_item(acc, tot_dr, tot_cr, tx_cnt, last_dt))
    return items


async def create_manual_fastag_ledger(
    session: AsyncSession,
    data: schemas.VehicleFastagLedgerCreate,
    office_id: Optional[int] = None,
) -> schemas.VehicleFastagLedgerListItem:
    """Create a manual Vehicle FASTag Ledger using Misc hierarchy and minimum default fields."""
    clean_name = data.name.strip()
    if not clean_name:
        raise HTTPException(status_code=400, detail="Ledger name is required.")

    dup_name_stmt = select(Account).where(func.lower(Account.name) == clean_name.lower())
    if office_id is not None:
        dup_name_stmt = dup_name_stmt.where(Account.issuing_office_id == office_id)
    dup_name = (await session.execute(dup_name_stmt)).scalar_one_or_none()
    if dup_name:
        raise HTTPException(status_code=400, detail=f"Ledger '{clean_name}' already exists.")

    default_gid, default_sgid = await ensure_fastag_ledger_hierarchy(session, office_id=office_id)
    group_id = data.group_id or default_gid
    subgroup_id = data.subgroup_id

    grp = await session.get(GroupInPrimary, group_id)
    if not grp or (office_id is not None and grp.issuing_office_id not in (None, office_id)):
        raise HTTPException(status_code=400, detail="Selected Group in Primary does not exist in Misc masters.")

    if subgroup_id is not None:
        subgrp = await session.get(SubgroupInGroup, subgroup_id)
        if not subgrp or subgrp.group_id != group_id or (office_id is not None and subgrp.issuing_office_id not in (None, office_id)):
            raise HTTPException(status_code=400, detail="Selected Subgroup does not belong to the chosen Group in Primary.")
    elif group_id == default_gid:
        subgroup_id = default_sgid
    else:
        sub_q = select(SubgroupInGroup.id).where(SubgroupInGroup.group_id == group_id)
        if office_id is not None:
            sub_q = sub_q.where(SubgroupInGroup.issuing_office_id == office_id)
        first_sub = (await session.execute(sub_q.limit(1))).scalar_one_or_none()
        subgroup_id = first_sub

    if data.company_vehicle_id:
        veh = await session.get(CompanyVehicle, data.company_vehicle_id)
        if not veh:
            raise HTTPException(status_code=404, detail="Selected Company Vehicle not found.")
        if office_id is not None and veh.issuing_office_id not in (None, office_id):
            raise HTTPException(status_code=403, detail="Company Vehicle belongs to another issuing office.")
        existing_veh_q = select(Account).where(Account.fastag_vehicle_id == data.company_vehicle_id)
        if office_id is not None:
            existing_veh_q = existing_veh_q.where(Account.issuing_office_id == office_id)
        existing_veh_ft = (await session.execute(existing_veh_q)).scalar_one_or_none()
        if existing_veh_ft:
            raise HTTPException(
                status_code=400,
                detail=f"Vehicle {veh.vehicle_number} already has FASTag ledger '{existing_veh_ft.name}'.",
            )

    code_val = (data.code or "").strip().upper()
    if not code_val:
        base_slug = re.sub(r"[^A-Z0-9]+", "_", clean_name.upper()).strip("_")[:24] or "FASTAG"
        cnt_q = select(func.count(Account.id)).where(Account.ledger_type == VEHICLE_FASTAG_LEDGER_TYPE)
        if office_id is not None:
            cnt_q = cnt_q.where(Account.issuing_office_id == office_id)
        cnt = (await session.execute(cnt_q)).scalar() or 0
        code_val = f"FTAG_{base_slug}_{cnt + 1:03d}"[:50]

    dup_code_q = select(Account).where(Account.code == code_val)
    if office_id is not None:
        dup_code_q = dup_code_q.where(Account.issuing_office_id == office_id)
    dup_code = (await session.execute(dup_code_q)).scalar_one_or_none()
    if dup_code:
        raise HTTPException(status_code=400, detail=f"Ledger code '{code_val}' already exists.")

    open_type = (data.opening_balance_type or "DR").strip().upper()
    if open_type not in ("DR", "CR"):
        raise HTTPException(status_code=400, detail="Opening balance type must be DR or CR.")

    acc = Account(
        issuing_office_id=office_id,
        name=clean_name,
        code=code_val,
        group_id=group_id,
        subgroup_id=subgroup_id,
        opening_balance=Decimal(str(data.opening_balance or "0.00")),
        opening_balance_type=open_type,
        ledger_type=VEHICLE_FASTAG_LEDGER_TYPE,
        fastag_vehicle_id=data.company_vehicle_id,
        is_active=True,
    )
    session.add(acc)
    await session.commit()

    acc = (
        await session.execute(
            select(Account)
            .options(
                selectinload(Account.group).selectinload(GroupInPrimary.primary_group),
                selectinload(Account.subgroup),
                selectinload(Account.fastag_vehicle),
            )
            .where(Account.id == acc.id)
        )
    ).scalar_one()
    return _serialize_fastag_ledger_item(acc, Decimal("0.00"), Decimal("0.00"), 0, None)


async def update_manual_fastag_ledger(
    session: AsyncSession,
    account_id: int,
    data: schemas.VehicleFastagLedgerUpdate,
    office_id: Optional[int] = None,
) -> schemas.VehicleFastagLedgerListItem:
    """Update an existing Vehicle FASTag Ledger (name, code, misc hierarchy, opening balance, status)."""
    acc = await session.get(Account, account_id)
    if not acc or (
        getattr(acc, "ledger_type", None) != VEHICLE_FASTAG_LEDGER_TYPE
        and not getattr(acc, "fastag_vehicle_id", None)
    ):
        raise HTTPException(status_code=404, detail="Vehicle FASTag ledger not found.")
    if office_id is not None and acc.issuing_office_id != office_id:
        raise HTTPException(status_code=403, detail="Vehicle FASTag ledger belongs to another issuing office.")

    eff_office_id = acc.issuing_office_id or office_id

    if data.name is not None:
        clean_name = data.name.strip()
        if not clean_name:
            raise HTTPException(status_code=400, detail="Ledger name cannot be empty.")
        dup_q = select(Account).where(func.lower(Account.name) == clean_name.lower(), Account.id != account_id)
        if eff_office_id is not None:
            dup_q = dup_q.where(Account.issuing_office_id == eff_office_id)
        dup = (await session.execute(dup_q)).scalar_one_or_none()
        if dup:
            raise HTTPException(status_code=400, detail=f"Ledger '{clean_name}' already exists.")
        acc.name = clean_name

    if data.code is not None and data.code.strip():
        clean_code = data.code.strip().upper()
        dup_cq = select(Account).where(Account.code == clean_code, Account.id != account_id)
        if eff_office_id is not None:
            dup_cq = dup_cq.where(Account.issuing_office_id == eff_office_id)
        dup_c = (await session.execute(dup_cq)).scalar_one_or_none()
        if dup_c:
            raise HTTPException(status_code=400, detail=f"Ledger code '{clean_code}' already exists.")
        acc.code = clean_code

    if data.group_id is not None:
        grp = await session.get(GroupInPrimary, data.group_id)
        if not grp or (eff_office_id is not None and grp.issuing_office_id not in (None, eff_office_id)):
            raise HTTPException(status_code=400, detail="Selected Group in Primary not found.")
        acc.group_id = data.group_id

    if data.subgroup_id is not None:
        subgrp = await session.get(SubgroupInGroup, data.subgroup_id)
        if not subgrp or subgrp.group_id != acc.group_id or (eff_office_id is not None and subgrp.issuing_office_id not in (None, eff_office_id)):
            raise HTTPException(status_code=400, detail="Selected Subgroup does not belong to the chosen Group in Primary.")
        acc.subgroup_id = data.subgroup_id

    if data.opening_balance is not None:
        acc.opening_balance = Decimal(str(data.opening_balance))

    if data.opening_balance_type is not None:
        ot = data.opening_balance_type.strip().upper()
        if ot not in ("DR", "CR"):
            raise HTTPException(status_code=400, detail="Opening balance type must be DR or CR.")
        acc.opening_balance_type = ot

    if data.is_active is not None:
        acc.is_active = data.is_active

    await session.commit()
    items = await list_vehicle_fastag_ledgers(session, office_id=eff_office_id)
    for itm in items:
        if itm.id == account_id:
            return itm
    raise HTTPException(status_code=404, detail="Updated Vehicle FASTag ledger not found.")


def _as_utc_dt(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _max_dt(*values: Optional[datetime]) -> Optional[datetime]:
    best: Optional[datetime] = None
    for val in values:
        norm = _as_utc_dt(val)
        if norm is not None and (best is None or norm > best):
            best = norm
    return best


async def list_combined_master_ledgers(
    session: AsyncSession,
    office_id: Optional[int] = None,
    user_office_ids: Optional[List[int]] = None,
    is_admin: bool = True,
) -> List[schemas.CombinedMasterLedgerItem]:
    """
    Combine all Master Ledger categories into one flat list sorted by most recently updated first.
    """
    clients = await list_billing_client_ledgers(session, office_id=office_id, include_unassigned=False)
    vendors = await list_vendor_ledgers(session, office_id=office_id, include_unassigned=False)
    drivers = await list_driver_ledgers(session, office_id=office_id, include_unassigned=False)
    vehicles = await list_company_vehicle_ledgers(session, office_id=office_id)
    banks = await list_company_bank_account_ledgers(
        session,
        office_id=office_id,
        user_office_ids=user_office_ids,
        is_admin=is_admin,
    )
    cash_accounts = await list_cash_account_ledgers(session, office_id=office_id)
    duties_taxes = await list_duties_and_taxes_ledgers(session, office_id=office_id)
    staff_imprests = await list_staff_imprest_ledgers(session, office_id=office_id, include_unassigned=False)
    fastag_ledgers = await list_vehicle_fastag_ledgers(session, office_id=office_id)

    # Latest ledger entry / voucher activity per Account ID
    le_ts_stmt = (
        select(
            LedgerEntry.account_id,
            func.max(LedgerEntry.created_at),
            func.max(LedgerEntry.cleared_at),
            func.max(Voucher.updated_at),
        )
        .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
        .where(Voucher.is_void == False)
        .group_by(LedgerEntry.account_id)
    )
    if office_id is not None:
        le_ts_stmt = le_ts_stmt.where(Voucher.issuing_office_id == office_id)
    acc_activity_ts: Dict[int, datetime] = {}
    for aid, le_created, le_cleared, v_upd in (await session.execute(le_ts_stmt)).all():
        best = _max_dt(le_created, le_cleared, v_upd)
        if best is not None:
            acc_activity_ts[aid] = best

    # Map Account updated_at + linked party IDs
    acc_stmt = select(
        Account.id,
        Account.updated_at,
        Account.created_at,
        Account.billing_client_id,
        Account.vendor_id,
        Account.driver_id,
        Account.company_vehicle_id,
        Account.employee_id,
    )
    if office_id is not None:
        acc_stmt = acc_stmt.where(Account.issuing_office_id == office_id)
    acc_ts_by_id: Dict[int, datetime] = {}
    acc_ts_by_party: Dict[Tuple[str, int], datetime] = {}
    for aid, a_upd, a_crt, bc_id, vend_id, drv_id, veh_id, emp_id in (await session.execute(acc_stmt)).all():
        combined_ts = _max_dt(a_upd, a_crt, acc_activity_ts.get(aid))
        if combined_ts is not None:
            acc_ts_by_id[aid] = combined_ts
            for p_key, p_val in (
                ("BILLING_CLIENT", bc_id),
                ("VENDOR", vend_id),
                ("DRIVER", drv_id),
                ("COMPANY_VEHICLE", veh_id),
                ("STAFF_IMPREST", emp_id),
            ):
                if p_val is not None:
                    acc_ts_by_party[(p_key, p_val)] = _max_dt(acc_ts_by_party.get((p_key, p_val)), combined_ts)

    # Latest Voucher updated_at by direct party/bank/vehicle foreign keys
    voucher_ts_by_party: Dict[Tuple[str, int], datetime] = {}
    for p_key, fk_col in (
        ("BILLING_CLIENT", Voucher.billing_client_id),
        ("VENDOR", Voucher.vendor_id),
        ("DRIVER", Voucher.driver_id),
        ("COMPANY_VEHICLE", Voucher.company_vehicle_id),
        ("COMPANY_BANK_ACCOUNT", Voucher.company_bank_account_id),
    ):
        v_ts_stmt = (
            select(fk_col, func.max(Voucher.updated_at))
            .where(Voucher.is_void == False, fk_col.is_not(None))
            .group_by(fk_col)
        )
        if office_id is not None:
            v_ts_stmt = v_ts_stmt.where(Voucher.issuing_office_id == office_id)
        for p_val, v_upd in (await session.execute(v_ts_stmt)).all():
            voucher_ts_by_party[(p_key, p_val)] = _max_dt(voucher_ts_by_party.get((p_key, p_val)), v_upd)

    # Entity updated_at timestamps for newly created / edited master ledgers
    entity_ts: Dict[Tuple[str, int], datetime] = {}
    for p_key, model in (
        ("BILLING_CLIENT", BillingClient),
        ("VENDOR", Vendor),
        ("DRIVER", Driver),
        ("COMPANY_VEHICLE", CompanyVehicle),
        ("COMPANY_BANK_ACCOUNT", CompanyBankAccount),
        ("STAFF_IMPREST", EmployeeMaster),
    ):
        ent_stmt = select(model.id, model.updated_at, model.created_at)
        if office_id is not None and hasattr(model, "issuing_office_id"):
            ent_stmt = ent_stmt.where(model.issuing_office_id == office_id)
        for eid, e_upd, e_crt in (await session.execute(ent_stmt)).all():
            ts = _max_dt(e_upd, e_crt)
            if ts is not None:
                entity_ts[(p_key, eid)] = ts

    def _party_ts(cat: str, entity_id: int, account_id: Optional[int] = None) -> Optional[datetime]:
        return _max_dt(
            entity_ts.get((cat, entity_id)),
            acc_ts_by_party.get((cat, entity_id)),
            voucher_ts_by_party.get((cat, entity_id)),
            acc_ts_by_id.get(account_id) if account_id else None,
        )

    items: List[schemas.CombinedMasterLedgerItem] = []

    for c in clients:
        extra = " • ".join([x for x in (c.company_name, c.phone, f"GST: {c.gstin}" if c.gstin else None, f"PAN: {c.pan}" if c.pan else None) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=c.id,
            name=c.name,
            code=c.code or f"BC-{c.id:04d}",
            category="BILLING_CLIENT",
            category_label="Billing Client",
            group_name="Current Assets",
            subgroup_name="Sundry Debtors • Corporate Debtors",
            opening_balance=c.opening_balance,
            opening_balance_type=c.opening_balance_type,
            total_debit=c.total_debit,
            total_credit=c.total_credit,
            current_balance=c.outstanding_balance,
            balance_type=c.balance_type or "DR",
            transaction_count=c.transaction_count,
            last_transaction_date=c.last_transaction_date,
            last_updated_at=_party_ts("BILLING_CLIENT", c.id),
            extra_info=extra or None,
        ))

    for v in vendors:
        extra = " • ".join([x for x in (v.phone, f"PAN: {v.pan}" if v.pan else None, f"GST: {v.gstin}" if v.gstin else None) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=v.id,
            name=v.name,
            code=v.code or f"VEND-{v.id:04d}",
            category="VENDOR",
            category_label="Vendor",
            group_name="Current Liabilities",
            subgroup_name="Sundry Creditors • Suppliers / Creditors",
            opening_balance=v.opening_balance,
            opening_balance_type=v.opening_balance_type,
            total_debit=v.total_debit,
            total_credit=v.total_credit,
            current_balance=v.outstanding_payable,
            balance_type=v.balance_type or "CR",
            transaction_count=v.transaction_count,
            last_transaction_date=v.last_transaction_date,
            last_updated_at=_party_ts("VENDOR", v.id),
            extra_info=extra or None,
        ))

    for d in drivers:
        extra = " • ".join([x for x in (d.phone, f"DL: {d.license_number}" if d.license_number else None) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=d.id,
            name=d.name,
            code=d.driver_id or f"DRV-{d.id:04d}",
            category="DRIVER",
            category_label="Driver",
            group_name="Current Assets",
            subgroup_name="Loans & Advances (Asset) • Driver Advances",
            opening_balance=d.opening_balance,
            opening_balance_type=d.opening_balance_type,
            total_debit=d.total_advances,
            total_credit=d.total_expenses,
            current_balance=d.current_balance,
            balance_type=d.balance_type or "DR",
            transaction_count=d.transaction_count,
            last_transaction_date=d.last_transaction_date,
            last_updated_at=_party_ts("DRIVER", d.id),
            extra_info=extra or None,
        ))

    for veh in vehicles:
        extra = " • ".join([x for x in (veh.vehicle_type, f"{veh.capacity_mt} MT" if veh.capacity_mt else None, f"Driver: {veh.default_driver_name}" if veh.default_driver_name else None) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=veh.id,
            name=veh.vehicle_number,
            code=veh.ledger_code or veh.vehicle_type or f"VEH-{veh.id:04d}",
            category="COMPANY_VEHICLE",
            category_label="Vehicle Fleet",
            group_name=veh.group_name or "Fixed Assets",
            subgroup_name=veh.subgroup_name or "Company Owned Fleet Vehicles",
            opening_balance=veh.opening_balance,
            opening_balance_type=veh.opening_balance_type,
            total_debit=veh.total_debit,
            total_credit=veh.total_credit,
            current_balance=veh.current_balance,
            balance_type=veh.balance_type or "DR",
            transaction_count=veh.transaction_count,
            last_transaction_date=veh.last_transaction_date,
            last_updated_at=_party_ts("COMPANY_VEHICLE", veh.id, veh.ledger_id),
            extra_info=extra or None,
        ))

    for b in banks:
        extra = " • ".join([x for x in (b.branch_name, f"IFSC: {b.ifsc_code}" if b.ifsc_code else None) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=b.id,
            name=b.bank_name or b.ledger_name or "Bank Account",
            code=f"A/C: {b.account_number_masked}" if b.account_number_masked else (b.ledger_name or b.account_type),
            category="COMPANY_BANK_ACCOUNT",
            category_label="Bank",
            group_name="Current Assets",
            subgroup_name="Bank Accounts",
            opening_balance=b.opening_balance,
            opening_balance_type=b.opening_balance_type,
            total_debit=b.total_debit,
            total_credit=b.total_credit,
            current_balance=b.current_balance,
            balance_type=b.balance_type or "DR",
            transaction_count=b.transaction_count,
            last_transaction_date=b.last_transaction_date,
            last_updated_at=_party_ts("COMPANY_BANK_ACCOUNT", b.id, b.ledger_id),
            extra_info=extra or None,
        ))

    for c in cash_accounts:
        extra = " • ".join([x for x in (c.issuing_office_name or "All Offices", c.group_name) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=c.id,
            name=c.name,
            code=c.code,
            category="CASH_ACCOUNT",
            category_label="Cash",
            group_name=c.group_name or "Cash-in-hand",
            subgroup_name=c.subgroup_name or "Cash-in-hand",
            opening_balance=c.opening_balance,
            opening_balance_type=c.opening_balance_type,
            total_debit=c.total_debit,
            total_credit=c.total_credit,
            current_balance=c.current_balance,
            balance_type=c.balance_type or "DR",
            transaction_count=c.transaction_count,
            last_transaction_date=c.last_transaction_date,
            last_updated_at=acc_ts_by_id.get(c.id),
            extra_info=extra or None,
        ))

    for t in duties_taxes:
        extra = " • ".join([x for x in (t.group_name, t.subgroup_name) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=t.id,
            name=t.name,
            code=t.code,
            category="DUTIES_AND_TAXES",
            category_label="Duties & Taxes",
            group_name=t.group_name or "Current Liabilities",
            subgroup_name=t.subgroup_name or "Duties & Taxes",
            opening_balance=t.opening_balance,
            opening_balance_type=t.opening_balance_type,
            total_debit=t.total_debit,
            total_credit=t.total_credit,
            current_balance=t.current_balance,
            balance_type=t.balance_type or "CR",
            transaction_count=t.transaction_count,
            last_transaction_date=t.last_transaction_date,
            last_updated_at=acc_ts_by_id.get(t.id),
            extra_info=extra or None,
        ))

    for s in staff_imprests:
        extra = " • ".join([x for x in (s.department, s.phone) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=s.id,
            name=s.name,
            code=s.employee_code or s.account_code or f"EMP-{s.id}",
            category="STAFF_IMPREST",
            category_label="Staff Imprest",
            group_name="Current Assets",
            subgroup_name=s.subgroup_name or "Staff Imprest & Operating Float",
            opening_balance=s.opening_balance,
            opening_balance_type=s.opening_balance_type,
            total_debit=s.total_advances,
            total_credit=s.total_expenses,
            current_balance=s.current_balance,
            balance_type=s.balance_type or "DR",
            transaction_count=s.transaction_count,
            last_transaction_date=s.last_transaction_date,
            last_updated_at=_party_ts("STAFF_IMPREST", s.id, s.account_id),
            extra_info=extra or None,
        ))

    for ft in fastag_ledgers:
        extra = " • ".join([x for x in ("Auto Vehicle" if ft.source_type == "DEFAULT" else "Manual", ft.vehicle_number) if x])
        items.append(schemas.CombinedMasterLedgerItem(
            id=ft.id,
            name=ft.name,
            code=ft.code,
            category="VEHICLE_FASTAG",
            category_label="Vehicle Fastag",
            group_name=ft.group_name or "Current Assets",
            subgroup_name=ft.subgroup_name or "Vehicle FASTag Wallets",
            opening_balance=ft.opening_balance,
            opening_balance_type=ft.opening_balance_type,
            total_debit=ft.total_debit,
            total_credit=ft.total_credit,
            current_balance=ft.current_balance,
            balance_type=ft.balance_type or "DR",
            transaction_count=ft.transaction_count,
            last_transaction_date=ft.last_transaction_date,
            last_updated_at=acc_ts_by_id.get(ft.id),
            extra_info=extra or None,
        ))

    # Stable two-pass sort: A-Z tiebreak first, then most recently updated / active on top
    items.sort(key=lambda x: (x.name or "").lower())
    items.sort(
        key=lambda x: (
            x.last_updated_at.timestamp() if x.last_updated_at else 0.0,
            x.last_transaction_date.toordinal() if x.last_transaction_date else 0,
            x.transaction_count or 0,
        ),
        reverse=True,
    )
    return items

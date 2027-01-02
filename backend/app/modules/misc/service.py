from datetime import date
from typing import List, Optional, Dict, Any
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func
from sqlalchemy.orm import load_only, raiseload, selectinload
from app.tenant_db.models import CompanyBankAccount
from fastapi import HTTPException, status
from app.tenant_db.models import (
    Branch,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    Account,
    EmployeeMaster,
    LedgerEntry,
    ChargeHead,
    TaxCategory,
)
from app.modules.misc.schemas import (
    PrimaryGroupCreate, PrimaryGroupUpdate,
    GroupInPrimaryCreate, GroupInPrimaryUpdate,
    SubgroupInGroupCreate, SubgroupInGroupUpdate,
    AccountCreate, AccountUpdate,
    EmployeeMasterCreate, EmployeeMasterUpdate,
    ChargeHeadCreate, ChargeHeadUpdate,
    TaxCategoryCreate, TaxCategoryUpdate,
)

# ------------------------------------------------------------------------------
# Primary Group Service
# ------------------------------------------------------------------------------
async def get_primary_groups(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[PrimaryGroup]:
    stmt = select(PrimaryGroup).order_by(PrimaryGroup.id)
    if office_id is not None:
        stmt = stmt.where(PrimaryGroup.issuing_office_id == office_id)
    res = await session.execute(stmt)
    return list(res.scalars().all())

async def get_primary_group_by_id(session: AsyncSession, item_id: int) -> PrimaryGroup:
    stmt = select(PrimaryGroup).where(PrimaryGroup.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Primary Group not found")
    return item

async def create_primary_group(
    session: AsyncSession, data: PrimaryGroupCreate, office_id: Optional[int] = None
) -> PrimaryGroup:
    stmt = select(PrimaryGroup).where(PrimaryGroup.code == data.code)
    if office_id is not None:
        stmt = stmt.where(PrimaryGroup.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Primary Group with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = PrimaryGroup(**payload)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item

async def update_primary_group(session: AsyncSession, item_id: int, data: PrimaryGroupUpdate) -> PrimaryGroup:
    item = await get_primary_group_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    await session.refresh(item)
    return item

async def delete_primary_group(session: AsyncSession, item_id: int) -> bool:
    item = await get_primary_group_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Group in Primary Service
# ------------------------------------------------------------------------------
async def get_groups_in_primary(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[GroupInPrimary]:
    stmt = select(GroupInPrimary).options(selectinload(GroupInPrimary.primary_group)).order_by(GroupInPrimary.id)
    if office_id is not None:
        stmt = stmt.where(GroupInPrimary.issuing_office_id == office_id)
    res = await session.execute(stmt)
    return list(res.scalars().all())

async def get_group_in_primary_by_id(session: AsyncSession, item_id: int) -> GroupInPrimary:
    stmt = select(GroupInPrimary).options(selectinload(GroupInPrimary.primary_group)).where(GroupInPrimary.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group in Primary not found")
    return item

async def create_group_in_primary(
    session: AsyncSession, data: GroupInPrimaryCreate, office_id: Optional[int] = None
) -> GroupInPrimary:
    stmt = select(GroupInPrimary).where(GroupInPrimary.code == data.code)
    if office_id is not None:
        stmt = stmt.where(GroupInPrimary.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Group with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = GroupInPrimary(**payload)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return await get_group_in_primary_by_id(session, item.id)

async def update_group_in_primary(session: AsyncSession, item_id: int, data: GroupInPrimaryUpdate) -> GroupInPrimary:
    item = await get_group_in_primary_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    return await get_group_in_primary_by_id(session, item.id)

async def delete_group_in_primary(session: AsyncSession, item_id: int) -> bool:
    item = await get_group_in_primary_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Subgroup in Group Service
# ------------------------------------------------------------------------------
async def get_subgroups(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[SubgroupInGroup]:
    stmt = select(SubgroupInGroup).options(selectinload(SubgroupInGroup.group)).order_by(SubgroupInGroup.id)
    if office_id is not None:
        stmt = stmt.where(SubgroupInGroup.issuing_office_id == office_id)
    res = await session.execute(stmt)
    return list(res.scalars().all())

async def get_subgroup_by_id(session: AsyncSession, item_id: int) -> SubgroupInGroup:
    stmt = select(SubgroupInGroup).options(selectinload(SubgroupInGroup.group)).where(SubgroupInGroup.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subgroup not found")
    return item

async def create_subgroup(
    session: AsyncSession, data: SubgroupInGroupCreate, office_id: Optional[int] = None
) -> SubgroupInGroup:
    stmt = select(SubgroupInGroup).where(SubgroupInGroup.code == data.code)
    if office_id is not None:
        stmt = stmt.where(SubgroupInGroup.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Subgroup with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = SubgroupInGroup(**payload)
    session.add(item)
    await session.commit()
    return await get_subgroup_by_id(session, item.id)

async def update_subgroup(session: AsyncSession, item_id: int, data: SubgroupInGroupUpdate) -> SubgroupInGroup:
    item = await get_subgroup_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    return await get_subgroup_by_id(session, item.id)

async def delete_subgroup(session: AsyncSession, item_id: int) -> bool:
    item = await get_subgroup_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Account Service
# ------------------------------------------------------------------------------
async def _ensure_driver_accounts(session: AsyncSession, office_id: Optional[int] = None) -> None:
    """Provision missing driver and vehicle FASTag ledger accounts in the active issuing office."""
    from sqlalchemy import exists
    from app.tenant_db.models import CompanyVehicle, Driver

    has_coa = (await session.execute(select(Account.id).limit(1))).scalar_one_or_none()
    if not has_coa:
        return

    dirty = False

    missing_q = select(Driver.id, Driver.name, Driver.issuing_office_id).where(
        or_(Driver.is_active == True, Driver.is_active.is_(None)),
        ~exists(select(1).where(Account.driver_id == Driver.id)),
    )
    if office_id is not None:
        missing_q = missing_q.where(Driver.issuing_office_id == office_id)
    missing_drivers = (await session.execute(missing_q)).all()
    if missing_drivers:
        from app.modules.accounts.master_ledger_service import get_or_create_party_account

        for drv_id, drv_name, drv_office_id in missing_drivers:
            await get_or_create_party_account(
                session,
                "DRIVER",
                drv_id,
                drv_name,
                f"DRV_{drv_id:04d}",
                office_id=drv_office_id if drv_office_id is not None else office_id,
            )
        dirty = True

    missing_ft_q = select(CompanyVehicle.id, CompanyVehicle.vehicle_number, CompanyVehicle.issuing_office_id).where(
        or_(CompanyVehicle.is_active == True, CompanyVehicle.is_active.is_(None)),
        ~exists(select(1).where(Account.fastag_vehicle_id == CompanyVehicle.id)),
    )
    if office_id is not None:
        missing_ft_q = missing_ft_q.where(CompanyVehicle.issuing_office_id == office_id)
    missing_vehs = (await session.execute(missing_ft_q)).all()
    if missing_vehs:
        from app.modules.accounts.master_ledger_service import get_or_create_party_account

        for veh_id, veh_no, veh_office_id in missing_vehs:
            await get_or_create_party_account(
                session,
                "VEHICLE_FASTAG",
                veh_id,
                veh_no,
                f"FTAG_{veh_id:04d}",
                office_id=veh_office_id if veh_office_id is not None else office_id,
            )
        dirty = True

    if dirty:
        await session.commit()


async def get_accounts(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[Account]:
    await _ensure_driver_accounts(session, office_id=office_id)
    stmt = (
        select(Account)
        .options(
            raiseload("*"),
            selectinload(Account.group).options(
                raiseload("*"),
                selectinload(GroupInPrimary.primary_group).options(raiseload("*")),
            ),
            selectinload(Account.subgroup).options(raiseload("*")),
            selectinload(Account.company_bank_account).options(raiseload("*")),
        )
        .where(
            Account.is_active == True,
            ~Account.code.in_(["ACC_HDFC_BANK", "ACC_ICICI_BANK", "ACC_SBI_BANK", "ACC_CHEQUE_CLEARING"]),
        )
        .order_by(Account.id)
    )
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    res = await session.execute(stmt)
    accounts = list(res.scalars().all())

    # For accounts under BANK group, only include real active created CompanyBankAccount records
    filtered: List[Account] = []
    for a in accounts:
        grp_code = (a.group.code if a.group else "").upper()
        if grp_code in ("BANK", "BANK_OD", "BANK_OCC"):
            if a.company_bank_account and a.company_bank_account.is_active:
                filtered.append(a)
        else:
            filtered.append(a)

    return filtered

async def get_account_by_id(session: AsyncSession, item_id: int) -> Account:
    stmt = select(Account).options(
        selectinload(Account.group),
        selectinload(Account.subgroup)
    ).where(Account.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return item

async def create_account(
    session: AsyncSession, data: AccountCreate, office_id: Optional[int] = None
) -> Account:
    stmt = select(Account).where(Account.code == data.code)
    if office_id is not None:
        stmt = stmt.where(Account.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Account with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = Account(**payload)
    session.add(item)
    await session.commit()
    return await get_account_by_id(session, item.id)

async def update_account(session: AsyncSession, item_id: int, data: AccountUpdate) -> Account:
    item = await get_account_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    return await get_account_by_id(session, item.id)

async def delete_account(session: AsyncSession, item_id: int) -> bool:
    item = await get_account_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Employee Master Service
# ------------------------------------------------------------------------------
async def get_employees(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[EmployeeMaster]:
    stmt = (
        select(EmployeeMaster)
        .options(
            selectinload(EmployeeMaster.imprest_account),
        )
        .order_by(EmployeeMaster.id)
    )
    if office_id is not None:
        stmt = stmt.where(EmployeeMaster.issuing_office_id == office_id)
    res = await session.execute(stmt)
    items = list(res.scalars().all())

    # Calculate live imprest balances for employees with an active imprest account
    from app.core.fy import derive_financial_year
    from app.modules.statements.opening_balance_service import get_fy_opening_snapshot, resolve_account_opening_tuple
    from app.tenant_db.models import Voucher

    _, _, emp_has_carried, emp_fy_start, emp_ob_map = await get_fy_opening_snapshot(
        session, financial_year=derive_financial_year(date.today()), office_id=office_id
    )

    account_ids = [e.imprest_account_id for e in items if e.imprest_account_id]
    ledger_totals: Dict[int, Dict[str, Any]] = {}
    if account_ids:
        le_stmt = (
            select(
                LedgerEntry.account_id,
                func.sum(LedgerEntry.debit_amount).label("total_debit"),
                func.sum(LedgerEntry.credit_amount).label("total_credit"),
            )
            .join(Voucher, LedgerEntry.voucher_id == Voucher.id)
            .where(
                LedgerEntry.account_id.in_(account_ids),
                LedgerEntry.is_reversal == False,
                Voucher.is_void == False,
            )
        )
        if emp_has_carried and emp_fy_start:
            le_stmt = le_stmt.where(LedgerEntry.entry_date >= emp_fy_start)
        le_stmt = le_stmt.group_by(LedgerEntry.account_id)
        le_res = await session.execute(le_stmt)
        for row in le_res.all():
            ledger_totals[row[0]] = {
                "total_debit": Decimal(str(row[1] or "0.00")),
                "total_credit": Decimal(str(row[2] or "0.00")),
            }

    for emp in items:
        if emp.imprest_account:
            open_bal, open_type = resolve_account_opening_tuple(
                emp.imprest_account, emp_ob_map, emp_has_carried, office_id=emp.imprest_account.issuing_office_id
            )
            stats = ledger_totals.get(emp.imprest_account.id, {})
            tot_dr = stats.get("total_debit", Decimal("0.00"))
            tot_cr = stats.get("total_credit", Decimal("0.00"))
            init_net = open_bal if open_type == "DR" else -open_bal
            net = init_net + tot_dr - tot_cr
            if net > Decimal("0.00"):
                setattr(emp, "current_imprest_balance", net)
                setattr(emp, "imprest_balance_type", "DR")
            elif net < Decimal("0.00"):
                setattr(emp, "current_imprest_balance", abs(net))
                setattr(emp, "imprest_balance_type", "CR")
            else:
                setattr(emp, "current_imprest_balance", Decimal("0.00"))
                setattr(emp, "imprest_balance_type", "NIL")
        else:
            setattr(emp, "current_imprest_balance", Decimal("0.00"))
            setattr(emp, "imprest_balance_type", "NIL")

    return items

async def get_employee_by_id(session: AsyncSession, item_id: int) -> EmployeeMaster:
    stmt = (
        select(EmployeeMaster)
        .options(
            selectinload(EmployeeMaster.imprest_account),
        )
        .where(EmployeeMaster.id == item_id)
        .execution_options(populate_existing=True)
    )
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    if item.imprest_account:
        le_stmt = (
            select(
                func.sum(LedgerEntry.debit_amount).label("total_debit"),
                func.sum(LedgerEntry.credit_amount).label("total_credit"),
            )
            .where(LedgerEntry.account_id == item.imprest_account.id)
        )
        row = (await session.execute(le_stmt)).first()
        tot_dr = Decimal(str(row[0] or "0.00")) if row else Decimal("0.00")
        tot_cr = Decimal(str(row[1] or "0.00")) if row else Decimal("0.00")
        open_bal = Decimal(str(item.imprest_account.opening_balance or "0.00"))
        open_type = item.imprest_account.opening_balance_type or "DR"
        init_net = open_bal if open_type == "DR" else -open_bal
        net = init_net + tot_dr - tot_cr
        if net > Decimal("0.00"):
            setattr(item, "current_imprest_balance", net)
            setattr(item, "imprest_balance_type", "DR")
        elif net < Decimal("0.00"):
            setattr(item, "current_imprest_balance", abs(net))
            setattr(item, "imprest_balance_type", "CR")
        else:
            setattr(item, "current_imprest_balance", Decimal("0.00"))
            setattr(item, "imprest_balance_type", "NIL")
    else:
        setattr(item, "current_imprest_balance", Decimal("0.00"))
        setattr(item, "imprest_balance_type", "NIL")

    return item

async def create_employee(
    session: AsyncSession, data: EmployeeMasterCreate, office_id: Optional[int] = None
) -> EmployeeMaster:
    emp_data = data.model_dump()
    if office_id is not None:
        emp_data["issuing_office_id"] = office_id
    if not emp_data.get("employee_code"):
        stmt = select(func.max(EmployeeMaster.id))
        max_id = (await session.execute(stmt)).scalar() or 0
        emp_code = f"EMP-{(max_id + 1):04d}"
        chk_stmt = select(EmployeeMaster.id).where(EmployeeMaster.employee_code == emp_code)
        if office_id is not None:
            chk_stmt = chk_stmt.where(EmployeeMaster.issuing_office_id == office_id)
        while (await session.execute(chk_stmt)).scalar_one_or_none():
            max_id += 1
            emp_code = f"EMP-{(max_id + 1):04d}"
            chk_stmt = select(EmployeeMaster.id).where(EmployeeMaster.employee_code == emp_code)
            if office_id is not None:
                chk_stmt = chk_stmt.where(EmployeeMaster.issuing_office_id == office_id)
        emp_data["employee_code"] = emp_code
    else:
        stmt = select(EmployeeMaster).where(EmployeeMaster.employee_code == emp_data["employee_code"])
        if office_id is not None:
            stmt = stmt.where(EmployeeMaster.issuing_office_id == office_id)
        existing = (await session.execute(stmt)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Employee code '{emp_data['employee_code']}' already exists")

    item = EmployeeMaster(**emp_data)
    session.add(item)
    await session.commit()

    return await get_employee_by_id(session, item.id)

async def update_employee(session: AsyncSession, item_id: int, data: EmployeeMasterUpdate) -> EmployeeMaster:
    item = await get_employee_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    if update_data.get("employee_code"):
        stmt = select(EmployeeMaster).where(
            EmployeeMaster.employee_code == update_data["employee_code"],
            EmployeeMaster.id != item_id,
        )
        if getattr(item, "issuing_office_id", None) is not None:
            stmt = stmt.where(EmployeeMaster.issuing_office_id == item.issuing_office_id)
        existing = (await session.execute(stmt)).scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Employee code '{update_data['employee_code']}' already exists")

    for field, value in update_data.items():
        setattr(item, field, value)

    await session.commit()

    return await get_employee_by_id(session, item.id)

async def activate_employee_imprest(
    session: AsyncSession,
    item_id: int,
    imprest_limit: Decimal = Decimal("0.00"),
    opening_balance: Decimal = Decimal("0.00"),
    opening_balance_type: str = "DR",
) -> EmployeeMaster:
    employee = await get_employee_by_id(session, item_id)

    # 1. Check or create Account for employee imprest
    account = None
    if employee.imprest_account_id:
        account = (await session.execute(select(Account).where(Account.id == employee.imprest_account_id))).scalar_one_or_none()

    emp_office_id = getattr(employee, "issuing_office_id", None)
    if not account:
        stmt = select(Account).where(
            or_(
                Account.employee_id == employee.id,
                Account.code == f"EMP_IMP_{employee.id:04d}",
                Account.name == f"Imprest - {employee.name}",
            )
        )
        if emp_office_id is not None:
            stmt = stmt.where(Account.issuing_office_id == emp_office_id)
        res = await session.execute(stmt)
        account = res.scalar_one_or_none()
    # Find group LOANS_ADV_ASSET or CA scoped to employee's office
    grp_stmt = select(GroupInPrimary).where(GroupInPrimary.code.in_(["LOANS_ADV_ASSET", "CA"]))
    if emp_office_id is not None:
        grp_stmt = grp_stmt.where(GroupInPrimary.issuing_office_id == emp_office_id)
    grp = (await session.execute(grp_stmt)).scalars().first()
    if not grp:
        grp_fallback = select(GroupInPrimary).where(or_(GroupInPrimary.name.ilike("%Loans & Advances%"), GroupInPrimary.code == "CA"))
        if emp_office_id is not None:
            grp_fallback = grp_fallback.where(GroupInPrimary.issuing_office_id == emp_office_id)
        grp = (await session.execute(grp_fallback)).scalars().first()
    group_id = grp.id if grp else 1

    # Find or create Subgroup Staff Imprest
    subgrp_stmt = select(SubgroupInGroup).where(
        or_(
            SubgroupInGroup.code == "CA_STAFF_IMPREST",
            SubgroupInGroup.name.ilike("%Staff Imprest%"),
            SubgroupInGroup.name.ilike("%Imprest%"),
        )
    )
    if emp_office_id is not None:
        subgrp_stmt = subgrp_stmt.where(SubgroupInGroup.issuing_office_id == emp_office_id)
    subgrp = (await session.execute(subgrp_stmt)).scalars().first()
    if not subgrp:
        subgrp = SubgroupInGroup(
            issuing_office_id=emp_office_id,
            name="Staff Imprest & Operating Float",
            code="CA_STAFF_IMPREST",
            group_id=group_id,
        )
        session.add(subgrp)
        await session.flush()
    subgroup_id = subgrp.id if subgrp else None

    bal_type = "CR" if (opening_balance_type or "DR").strip().upper() in ("CR", "CREDIT") else "DR"

    if not account:
        account = Account(
            issuing_office_id=emp_office_id,
            name=f"Imprest - {employee.name}",
            code=f"EMP_IMP_{employee.id:04d}",
            group_id=group_id,
            subgroup_id=subgroup_id,
            opening_balance=opening_balance,
            opening_balance_type=bal_type,
            employee_id=employee.id,
            is_active=True,
        )
        session.add(account)
        await session.flush()
    else:
        account.is_active = True
        account.employee_id = employee.id
        if (not employee.is_imprest_active) or opening_balance > Decimal("0.00"):
            account.opening_balance = opening_balance
            account.opening_balance_type = bal_type
        await session.flush()

    employee.is_imprest_active = True
    employee.imprest_limit = imprest_limit
    employee.imprest_account_id = account.id
    await session.commit()
    return await get_employee_by_id(session, item_id)

async def deactivate_employee_imprest(session: AsyncSession, item_id: int) -> EmployeeMaster:
    employee = await get_employee_by_id(session, item_id)
    employee.is_imprest_active = False
    await session.commit()
    return await get_employee_by_id(session, employee.id)

async def delete_employee(session: AsyncSession, item_id: int) -> bool:
    item = await get_employee_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Charge Head Service
# ------------------------------------------------------------------------------
DEFAULT_CHARGE_HEADS = [
    # Transport Bills / Invoices & LR Booking
    {"code": "FREIGHT", "name": "Basic Freight", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "FREIGHT_CHARGES", "name": "Freight Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "LORRY_FREIGHT", "name": "Lorry Freight / Carriage", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "HAMALI_LOADING", "name": "Hamali / Loading Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "LOADING", "name": "Loading Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "HAMALI", "name": "Hamali Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "UNLOADING", "name": "Unloading Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "DETENTION", "name": "Detention / Halting Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "TOLL", "name": "Toll Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "TOLL_OCTROI", "name": "Toll & Octroi", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "LABOUR", "name": "Labour Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "CRANE", "name": "Crane Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "FORKLIFT", "name": "Forklift Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "CARTAGE", "name": "Cartage", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "WARFAGE", "name": "Warfage Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "WAREHOUSING", "name": "Warehousing & Storage Services", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "OTHER_CHARGES", "name": "Other Surcharges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "OTHER_OPERATIONAL", "name": "Other Operational Charges", "charge_type": "ADDITION", "default_rate": Decimal("0.00")},
    {"code": "DISCOUNT", "name": "Discount", "charge_type": "DEDUCTION", "default_rate": Decimal("0.00")},
]
DEFAULT_CHARGE_HEAD_CODES = {c["code"] for c in DEFAULT_CHARGE_HEADS}


async def _validate_charge_head_account(session: AsyncSession, account_id: Optional[int]) -> None:
    if account_id is None:
        return
    stmt = (
        select(Account)
        .options(selectinload(Account.group).selectinload(GroupInPrimary.primary_group))
        .where(Account.id == account_id)
    )
    acc = (await session.execute(stmt)).scalar_one_or_none()
    if not acc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mapped ledger account not found")
    pg_code = (acc.group.primary_group.code if acc.group and acc.group.primary_group else "").upper()
    if pg_code not in ("INCOME", "EXPENSE"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Charge Head must map to an Income or Expense ledger (Balance Sheet / Tax accounts are not allowed).",
        )


async def ensure_default_charge_heads(
    session: AsyncSession,
    office_id: Optional[int] = None,
    auto_commit: bool = True,
    sync_missing: bool = False,
) -> List[ChargeHead]:
    stmt = select(ChargeHead).options(
        selectinload(ChargeHead.tax_category),
        selectinload(ChargeHead.account),
    ).order_by(ChargeHead.id)
    if office_id is not None:
        stmt = stmt.where(ChargeHead.issuing_office_id == office_id)
    items = list((await session.execute(stmt)).scalars().all())

    if sync_missing or not items or not any(c.code in DEFAULT_CHARGE_HEAD_CODES for c in items):
        target_office_id = office_id
        if target_office_id is None:
            target_office_id = (
                await session.execute(
                    select(Branch.id).order_by(Branch.is_head_office.desc(), Branch.id.asc()).limit(1)
                )
            ).scalar_one_or_none()

        existing_codes = {
            c.code
            for c in items
            if c.issuing_office_id == target_office_id
        }
        added = False
        for ch_data in DEFAULT_CHARGE_HEADS:
            if ch_data["code"] not in existing_codes:
                session.add(ChargeHead(issuing_office_id=target_office_id, is_active=True, **ch_data))
                added = True

        if added:
            if auto_commit:
                await session.commit()
            else:
                await session.flush()
            items = list((await session.execute(stmt)).scalars().all())

    return items


async def get_charge_heads(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[ChargeHead]:
    return await ensure_default_charge_heads(session, office_id=office_id, auto_commit=True)

async def get_charge_head_by_id(session: AsyncSession, item_id: int) -> ChargeHead:
    stmt = select(ChargeHead).options(
        selectinload(ChargeHead.tax_category),
        selectinload(ChargeHead.account),
    ).where(ChargeHead.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charge Head not found")
    return item

async def create_charge_head(
    session: AsyncSession, data: ChargeHeadCreate, office_id: Optional[int] = None
) -> ChargeHead:
    await _validate_charge_head_account(session, data.account_id)
    stmt = select(ChargeHead).where(ChargeHead.code == data.code)
    if office_id is not None:
        stmt = stmt.where(ChargeHead.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Charge Head with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = ChargeHead(**payload)
    session.add(item)
    await session.commit()
    return await get_charge_head_by_id(session, item.id)

async def update_charge_head(session: AsyncSession, item_id: int, data: ChargeHeadUpdate) -> ChargeHead:
    item = await get_charge_head_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    if "account_id" in update_data:
        await _validate_charge_head_account(session, update_data["account_id"])
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    return await get_charge_head_by_id(session, item.id)

async def delete_charge_head(session: AsyncSession, item_id: int) -> bool:
    item = await get_charge_head_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True


# ------------------------------------------------------------------------------
# Tax Category Service
# ------------------------------------------------------------------------------
async def get_tax_categories(
    session: AsyncSession, office_id: Optional[int] = None
) -> List[TaxCategory]:
    stmt = select(TaxCategory).order_by(TaxCategory.igst_rate.asc(), TaxCategory.id.asc())
    if office_id is not None:
        stmt = stmt.where(TaxCategory.issuing_office_id == office_id)
    res = await session.execute(stmt)
    items = list(res.scalars().all())
    if not items:
        standard_categories = [
            {"code": "GST_0", "name": "GST 0% (Exempt / Nil Rated)", "igst_rate": Decimal("0.00"), "cgst_rate": Decimal("0.00"), "sgst_rate": Decimal("0.00"), "is_rcm": False},
            {"code": "GST_5", "name": "GST 5%", "igst_rate": Decimal("5.00"), "cgst_rate": Decimal("2.50"), "sgst_rate": Decimal("2.50"), "is_rcm": False},
            {"code": "GST_12", "name": "GST 12%", "igst_rate": Decimal("12.00"), "cgst_rate": Decimal("6.00"), "sgst_rate": Decimal("6.00"), "is_rcm": False},
            {"code": "GST_18", "name": "GST 18%", "igst_rate": Decimal("18.00"), "cgst_rate": Decimal("9.00"), "sgst_rate": Decimal("9.00"), "is_rcm": False},
            {"code": "GST_28", "name": "GST 28%", "igst_rate": Decimal("28.00"), "cgst_rate": Decimal("14.00"), "sgst_rate": Decimal("14.00"), "is_rcm": False},
            {"code": "GTA_RCM_5", "name": "GST 5% (GTA RCM)", "igst_rate": Decimal("5.00"), "cgst_rate": Decimal("2.50"), "sgst_rate": Decimal("2.50"), "is_rcm": True},
        ]
        for cat_data in standard_categories:
            session.add(TaxCategory(issuing_office_id=office_id, **cat_data))
        await session.commit()
        res_q = select(TaxCategory).order_by(TaxCategory.igst_rate.asc(), TaxCategory.id.asc())
        if office_id is not None:
            res_q = res_q.where(TaxCategory.issuing_office_id == office_id)
        res = await session.execute(res_q)
        items = list(res.scalars().all())
    else:
        existing_rates = {Decimal(str(c.igst_rate)) for c in items}
        existing_codes = {c.code for c in items}
        added = False
        needed = [
            {"code": "GST_0", "name": "GST 0% (Exempt / Nil Rated)", "igst_rate": Decimal("0.00"), "cgst_rate": Decimal("0.00"), "sgst_rate": Decimal("0.00"), "is_rcm": False},
            {"code": "GST_5", "name": "GST 5%", "igst_rate": Decimal("5.00"), "cgst_rate": Decimal("2.50"), "sgst_rate": Decimal("2.50"), "is_rcm": False},
            {"code": "GST_18", "name": "GST 18%", "igst_rate": Decimal("18.00"), "cgst_rate": Decimal("9.00"), "sgst_rate": Decimal("9.00"), "is_rcm": False},
        ]
        for n in needed:
            if n["igst_rate"] not in existing_rates and n["code"] not in existing_codes and not (n["code"] == "GST_0" and "EXEMPT" in existing_codes):
                session.add(TaxCategory(issuing_office_id=office_id, **n))
                added = True
        if added:
            await session.commit()
            res_q = select(TaxCategory).order_by(TaxCategory.igst_rate.asc(), TaxCategory.id.asc())
            if office_id is not None:
                res_q = res_q.where(TaxCategory.issuing_office_id == office_id)
            res = await session.execute(res_q)
            items = list(res.scalars().all())
    return items

async def get_tax_category_by_id(session: AsyncSession, item_id: int) -> TaxCategory:
    stmt = select(TaxCategory).where(TaxCategory.id == item_id)
    res = await session.execute(stmt)
    item = res.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tax Category not found")
    return item

async def create_tax_category(
    session: AsyncSession, data: TaxCategoryCreate, office_id: Optional[int] = None
) -> TaxCategory:
    stmt = select(TaxCategory).where(TaxCategory.code == data.code)
    if office_id is not None:
        stmt = stmt.where(TaxCategory.issuing_office_id == office_id)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Tax Category with code '{data.code}' already exists")

    payload = data.model_dump()
    if office_id is not None:
        payload["issuing_office_id"] = office_id
    item = TaxCategory(**payload)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item

async def update_tax_category(session: AsyncSession, item_id: int, data: TaxCategoryUpdate) -> TaxCategory:
    item = await get_tax_category_by_id(session, item_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    await session.commit()
    await session.refresh(item)
    return item

async def delete_tax_category(session: AsyncSession, item_id: int) -> bool:
    item = await get_tax_category_by_id(session, item_id)
    await session.delete(item)
    await session.commit()
    return True

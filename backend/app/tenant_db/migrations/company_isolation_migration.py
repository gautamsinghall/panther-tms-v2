"""
Enterprise Multi-Company (Issuing Office) Isolation Migration & Branch Seeder.

Safely upgrades existing tenant databases so every operational, master, fleet,
accounting, AI, and configuration table is strictly isolated per `issuing_office_id`
(`profile_branches.id`), with per-office composite unique indexes and full
FK-lineage backfill that preserves all historical records without duplication
or cross-company misassignment.
"""
import logging
from decimal import Decimal
from typing import Dict, Optional
from sqlalchemy import select, update, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenant_db.models import (
    Branch,
    CompanySetting,
    EmailSetting,
    StaffEmailRecipient,
    BillingClient,
    Consignee,
    Consigner,
    Location,
    Vendor,
    Industry,
    GroupCompany,
    Unit,
    MethodOfPacking,
    LoadType,
    VehicleOwner,
    Driver,
    MarketVehicle,
    CompanyVehicle,
    Job,
    LR,
    HireChallan,
    ArrivalReport,
    PODRecord,
    LoadingSlip,
    EWayBill,
    TrackingPing,
    SIMTripRecord,
    FastagCooldown,
    FastagTripRecord,
    TollLog,
    FastagWalletTransaction,
    SimWalletTransaction,
    TaxApiTransaction,
    PrimaryGroup,
    GroupInPrimary,
    SubgroupInGroup,
    Account,
    EmployeeMaster,
    ChargeHead,
    TaxCategory,
    Voucher,
    VoucherItem,
    LedgerEntry,
    BillAllocation,
    EInvoiceRecord,
    TripExpense,
    TripExpenseLine,
    TripAdvance,
    TripAdvanceLine,
    FastagExpense,
    FastagExpenseLine,
    VehicleDocument,
    VehicleHealthRecord,
    TyreRecord,
    RepairServiceRecord,
    AdminSetting,
    AIOperationIdempotency,
    CompanyBankAccount,
    BankStatementImport,
    BankStatementLine,
    MasterAlias,
)

logger = logging.getLogger(__name__)


# All tables that must have `issuing_office_id INTEGER REFERENCES profile_branches(id)`
NEW_OFFICE_SCOPED_TABLES = [
    "company_settings",
    "general_industries",
    "general_group_companies",
    "general_units",
    "general_packing_methods",
    "general_load_types",
    "transport_vehicle_owners",
    "transport_drivers",
    "transport_market_vehicles",
    "transport_company_vehicles",
    "transport_pod_records",
    "transport_eway_bills",
    "transport_tracking_pings",
    "transport_sim_trips",
    "transport_fastag_cooldown",
    "transport_fastag_trips",
    "transport_fastag_toll_logs",
    "fastag_wallet_transactions",
    "sim_wallet_transactions",
    "tax_api_transactions",
    "misc_primary_groups",
    "misc_groups_in_primary",
    "misc_subgroups_in_group",
    "misc_accounts",
    "misc_employees",
    "misc_charge_heads",
    "misc_tax_categories",
    "accounts_ledger_entries",
    "accounts_bill_allocations",
    "einvoicing_records",
    "fleet_trip_expenses",
    "fleet_trip_advances",
    "fleet_fastag_expenses",
    "fleet_vehicle_documents",
    "fleet_vehicle_health",
    "fleet_tyres",
    "fleet_repair_services",
    "settings_series_masters",
    "settings_admin_settings",
    "profile_email_settings",
    "staff_email_recipients",
    "ai_operation_idempotency",
    "company_bank_accounts",
    "accounts_bank_statement_imports",
    "accounts_bank_statement_lines",
    "accounts_master_aliases",
    "general_billing_clients",
    "general_consignees",
    "general_consigners",
    "general_locations",
    "general_vendors",
    "transport_jobs",
    "transport_lrs",
    "transport_hire_challans",
    "transport_arrival_reports",
    "transport_loading_slips",
    "accounts_vouchers",
]

# Global unique single columns that must become composite `(issuing_office_id, col)`
PER_OFFICE_UNIQUE_SPECS = [
    ("company_settings", "issuing_office_id", "uq_company_settings_office"),
    ("general_industries", "name", "uq_general_industries_office_name"),
    ("general_group_companies", "company_name", "uq_general_group_companies_office_name"),
    ("general_units", "name", "uq_general_units_office_name"),
    ("general_units", "code", "uq_general_units_office_code"),
    ("general_packing_methods", "name", "uq_general_packing_methods_office_name"),
    ("general_load_types", "name", "uq_general_load_types_office_name"),
    ("transport_market_vehicles", "vehicle_number", "uq_transport_market_vehicles_office_num"),
    ("transport_company_vehicles", "vehicle_number", "uq_transport_company_vehicles_office_num"),
    ("transport_jobs", "job_number", "uq_transport_jobs_office_num"),
    ("transport_lrs", "lr_number", "uq_transport_lrs_office_num"),
    ("transport_hire_challans", "challan_number", "uq_transport_hcs_office_num"),
    ("transport_arrival_reports", "report_number", "uq_transport_ar_office_num"),
    ("transport_pod_records", "pod_number", "uq_transport_pod_office_num"),
    ("transport_loading_slips", "slip_number", "uq_transport_ls_office_num"),
    ("transport_eway_bills", "eway_bill_number", "uq_transport_ewb_office_num"),
    ("transport_sim_trips", "feed_unique_id", "uq_transport_sim_office_uid"),
    ("transport_fastag_cooldown", "vehicle_number", "uq_transport_fastag_cd_office_veh"),
    ("transport_fastag_trips", "trip_number", "uq_transport_fastag_trips_office_num"),
    ("misc_primary_groups", "name", "uq_misc_primary_groups_office_name"),
    ("misc_primary_groups", "code", "uq_misc_primary_groups_office_code"),
    ("misc_charge_heads", "code", "uq_misc_charge_heads_office_code"),
    ("misc_tax_categories", "code", "uq_misc_tax_categories_office_code"),
    ("accounts_vouchers", "voucher_number", "uq_accounts_vouchers_office_num"),
    ("fleet_trip_expenses", "expense_number", "uq_fleet_trip_expenses_office_num"),
    ("fleet_trip_advances", "advance_number", "uq_fleet_trip_advances_office_num"),
    ("fleet_fastag_expenses", "expense_number", "uq_fleet_fastag_expenses_office_num"),
    ("fleet_vehicle_health", "vehicle_number", "uq_fleet_vehicle_health_office_num"),
    ("fleet_tyres", "serial_number", "uq_fleet_tyres_office_sn"),
    ("fleet_repair_services", "job_card_number", "uq_fleet_repair_services_office_jc"),
    ("settings_admin_settings", "setting_key", "uq_settings_admin_office_key"),
    ("profile_email_settings", "issuing_office_id", "uq_profile_email_settings_office"),
    ("ai_operation_idempotency", "operation_id", "uq_ai_idempotency_office_op"),
]


async def ensure_company_isolation_schema(conn) -> None:
    """Adds `issuing_office_id` columns/indexes and replaces single-column unique constraints."""
    dialect = conn.dialect.name
    for tbl in NEW_OFFICE_SCOPED_TABLES:
        if dialect == "postgresql":
            try:
                # Savepoint isolates per-table DDL so one edge case never aborts all tables.
                async with conn.begin_nested():
                    await conn.execute(
                        text(f"ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS issuing_office_id INTEGER REFERENCES profile_branches(id);")
                    )
                    await conn.execute(
                        text(f"CREATE INDEX IF NOT EXISTS ix_{tbl}_issuing_office_id ON {tbl} (issuing_office_id);")
                    )
            except Exception as tbl_err:
                logger.warning("Failed ensuring issuing_office_id on %s: %s", tbl, tbl_err)
        else:
            # SQLite check
            cols_res = await conn.execute(text(f"PRAGMA table_info({tbl})"))
            col_names = {r[1] for r in cols_res.fetchall()}
            if col_names and "issuing_office_id" not in col_names:
                await conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN issuing_office_id INTEGER REFERENCES profile_branches(id)"))
                await conn.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{tbl}_issuing_office_id ON {tbl} (issuing_office_id)"))

    if dialect == "postgresql":
        # Dynamically drop legacy single-column unique constraints/indexes so branches can act as independent companies
        for tbl, col, uq_name in PER_OFFICE_UNIQUE_SPECS:
            try:
                # Savepoint prevents a duplicate-row index failure from rolling back column additions.
                async with conn.begin_nested():
                    if col == "issuing_office_id":
                        await conn.execute(
                            text(f"CREATE UNIQUE INDEX IF NOT EXISTS {uq_name} ON {tbl} (issuing_office_id);")
                        )
                        continue
                    # Find single-column unique constraints on (col)
                    con_res = await conn.execute(
                        text("""
                            SELECT c.conname
                            FROM pg_constraint c
                            JOIN pg_class t ON c.conrelid = t.oid
                            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(c.conkey)
                            WHERE t.relname = :tbl
                              AND c.contype = 'u'
                              AND array_length(c.conkey, 1) = 1
                              AND a.attname = :col
                        """),
                        {"tbl": tbl, "col": col},
                    )
                    for (conname,) in con_res.fetchall():
                        await conn.execute(text(f'ALTER TABLE {tbl} DROP CONSTRAINT IF EXISTS "{conname}";'))

                    # Find standalone single-column unique indexes on (col)
                    idx_res = await conn.execute(
                        text("""
                            SELECT i.relname
                            FROM pg_index ix
                            JOIN pg_class t ON ix.indrelid = t.oid
                            JOIN pg_class i ON ix.indexrelid = i.oid
                            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(ix.indkey)
                            WHERE t.relname = :tbl
                              AND ix.indisunique = true
                              AND ix.indisprimary = false
                              AND array_length(ix.indkey::int[], 1) = 1
                              AND a.attname = :col
                        """),
                        {"tbl": tbl, "col": col},
                    )
                    for (idxname,) in idx_res.fetchall():
                        await conn.execute(text(f'DROP INDEX IF EXISTS "{idxname}";'))

                    await conn.execute(
                        text(f"CREATE UNIQUE INDEX IF NOT EXISTS {uq_name} ON {tbl} (issuing_office_id, {col});")
                    )
            except Exception as uq_err:
                logger.warning("Failed updating unique index %s on %s(%s): %s", uq_name, tbl, col, uq_err)


async def ensure_office_settings_and_coa(
    db: AsyncSession,
    branch: Branch,
    source_office_id: Optional[int] = None,
) -> None:
    """
    Ensures a Branch has its own independent CompanySetting, EmailSetting,
    Tally Chart of Accounts (PrimaryGroup, GroupInPrimary, SubgroupInGroup, Account),
    ChargeHead, and TaxCategory rows so creating or running a new company never
    touches another office's configuration or ledgers.
    """
    office_id = branch.id

    # 1. CompanySetting for this office
    cs_res = await db.execute(
        select(CompanySetting).where(CompanySetting.issuing_office_id == office_id).limit(1)
    )
    if cs_res.scalar_one_or_none() is None:
        tpl_cs = None
        if source_office_id is not None:
            tpl_cs = (await db.execute(
                select(CompanySetting).where(CompanySetting.issuing_office_id == source_office_id).limit(1)
            )).scalar_one_or_none()
        if tpl_cs is None:
            tpl_cs = (await db.execute(select(CompanySetting).limit(1))).scalar_one_or_none()

        db.add(CompanySetting(
            issuing_office_id=office_id,
            company_name=branch.name or (tpl_cs.company_name if tpl_cs else "Panther Logistics"),
            gstin=branch.gstin or (tpl_cs.gstin if tpl_cs else None),
            pan=branch.pan or (tpl_cs.pan if tpl_cs else None),
            address=branch.address or (tpl_cs.address if tpl_cs else None),
            city=branch.city or (tpl_cs.city if tpl_cs else None),
            state=branch.state or (tpl_cs.state if tpl_cs else None),
            pincode=branch.pincode or (tpl_cs.pincode if tpl_cs else None),
            phone=branch.phone or (tpl_cs.phone if tpl_cs else None),
            email=branch.email or (tpl_cs.email if tpl_cs else None),
            bank_name=branch.bank_name or (tpl_cs.bank_name if tpl_cs else None),
            bank_account_no=branch.bank_account_no or (tpl_cs.bank_account_no if tpl_cs else None),
            bank_ifsc=branch.bank_ifsc or (tpl_cs.bank_ifsc if tpl_cs else None),
            bank_branch=branch.bank_branch or (tpl_cs.bank_branch if tpl_cs else None),
            issuing_office=branch.name,
            default_issuing_office_id=office_id,
            fastag_cooldown_minutes=tpl_cs.fastag_cooldown_minutes if tpl_cs else 10,
            ft_base_url=tpl_cs.ft_base_url if tpl_cs else "https://api.freighttiger.com/api/tether",
            wheelseye_base_url=tpl_cs.wheelseye_base_url if tpl_cs else "https://api.wheelseye.com",
        ))
        await db.flush()

    # 2. EmailSetting for this office
    es_res = await db.execute(
        select(EmailSetting).where(EmailSetting.issuing_office_id == office_id).limit(1)
    )
    if es_res.scalar_one_or_none() is None:
        db.add(EmailSetting(
            issuing_office_id=office_id,
            sender_name=branch.name or "PantherTMS Dispatch",
            sender_email=branch.email or "notifications@panthertms.com",
        ))
        await db.flush()

    # 3. Chart of Accounts (PrimaryGroup -> GroupInPrimary -> SubgroupInGroup -> System Accounts)
    pg_count_res = await db.execute(
        select(PrimaryGroup.id).where(PrimaryGroup.issuing_office_id == office_id).limit(1)
    )
    if pg_count_res.scalar_one_or_none() is None:
        from app.modules.misc.tally_chart_of_accounts import seed_tally_chart_of_accounts_for_office
        await seed_tally_chart_of_accounts_for_office(db, office_id=office_id)


async def backfill_historical_company_isolation(db: AsyncSession) -> dict:
    """
    Idempotently populates `issuing_office_id` across all legacy rows using foreign-key
    lineage first (e.g., POD -> LR, LedgerEntry -> Voucher, TripExpense -> HireChallan/LR)
    and assigns leftover unassigned records to Head Office, cloning system configuration
    and Tally Chart of Accounts for every branch and remapping child voucher references cleanly.
    """
    branches = (
        await db.execute(
            select(Branch).order_by(Branch.is_head_office.desc(), Branch.id.asc())
        )
    ).scalars().all()
    if not branches:
        return {"skipped": True, "reason": "no_branches"}

    hq = next((b for b in branches if b.is_head_office), branches[0])
    hq_id = hq.id
    stats: Dict[str, int] = {"hq_id": hq_id, "branches": len(branches)}

    # --- 1. Propagate parent document office IDs when child or linked document is NULL ---
    # Job -> Company/Client/Branch: orphan Jobs to HQ
    await db.execute(update(Job).where(Job.issuing_office_id.is_(None)).values(issuing_office_id=hq_id))

    # LR -> Job.issuing_office_id else HQ
    null_lrs = (await db.execute(select(LR).where(LR.issuing_office_id.is_(None)))).scalars().all()
    for lr in null_lrs:
        inferred = None
        if lr.job_id:
            inferred = (await db.execute(select(Job.issuing_office_id).where(Job.id == lr.job_id))).scalar_one_or_none()
        lr.issuing_office_id = inferred or hq_id

    # HireChallan -> LR.issuing_office_id else HQ
    null_hcs = (await db.execute(select(HireChallan).where(HireChallan.issuing_office_id.is_(None)))).scalars().all()
    for hc in null_hcs:
        inferred = None
        if hc.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == hc.lr_id))).scalar_one_or_none()
        hc.issuing_office_id = inferred or hq_id

    # LoadingSlip -> LR.issuing_office_id else HQ
    null_lss = (await db.execute(select(LoadingSlip).where(LoadingSlip.issuing_office_id.is_(None)))).scalars().all()
    for ls in null_lss:
        inferred = None
        if ls.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == ls.lr_id))).scalar_one_or_none()
        ls.issuing_office_id = inferred or hq_id

    # ArrivalReport -> HireChallan -> LR else HQ
    null_ars = (await db.execute(select(ArrivalReport).where(ArrivalReport.issuing_office_id.is_(None)))).scalars().all()
    for ar in null_ars:
        inferred = None
        if ar.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == ar.hire_challan_id))).scalar_one_or_none()
        if not inferred and ar.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == ar.lr_id))).scalar_one_or_none()
        ar.issuing_office_id = inferred or hq_id

    await db.flush()

    # --- 2. Child transport & compliance tables ---
    null_pods = (await db.execute(select(PODRecord).where(PODRecord.issuing_office_id.is_(None)))).scalars().all()
    for pod in null_pods:
        inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == pod.lr_id))).scalar_one_or_none()
        pod.issuing_office_id = inferred or hq_id

    null_ewbs = (await db.execute(select(EWayBill).where(EWayBill.issuing_office_id.is_(None)))).scalars().all()
    for ewb in null_ewbs:
        inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == ewb.lr_id))).scalar_one_or_none() if ewb.lr_id else None
        ewb.issuing_office_id = inferred or hq_id

    null_pings = (await db.execute(select(TrackingPing).where(TrackingPing.issuing_office_id.is_(None)))).scalars().all()
    for p in null_pings:
        inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == p.lr_id))).scalar_one_or_none() if p.lr_id else None
        p.issuing_office_id = inferred or hq_id

    null_sims = (await db.execute(select(SIMTripRecord).where(SIMTripRecord.issuing_office_id.is_(None)))).scalars().all()
    for s in null_sims:
        inferred = None
        if s.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == s.lr_id))).scalar_one_or_none()
        if not inferred and s.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == s.hire_challan_id))).scalar_one_or_none()
        s.issuing_office_id = inferred or hq_id

    null_ft = (await db.execute(select(FastagTripRecord).where(FastagTripRecord.issuing_office_id.is_(None)))).scalars().all()
    for ft in null_ft:
        inferred = None
        if ft.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == ft.lr_id))).scalar_one_or_none()
        if not inferred and ft.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == ft.hire_challan_id))).scalar_one_or_none()
        ft.issuing_office_id = inferred or hq_id

    await db.flush()

    null_tolls = (await db.execute(select(TollLog).where(TollLog.issuing_office_id.is_(None)))).scalars().all()
    for tl in null_tolls:
        inferred = (await db.execute(select(FastagTripRecord.issuing_office_id).where(FastagTripRecord.id == tl.fastag_trip_id))).scalar_one_or_none() if tl.fastag_trip_id else None
        tl.issuing_office_id = inferred or hq_id

    # --- 3. Fleet Expenses & Advances ---
    null_exps = (await db.execute(select(TripExpense).where(TripExpense.issuing_office_id.is_(None)))).scalars().all()
    for te in null_exps:
        inferred = None
        if te.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == te.hire_challan_id))).scalar_one_or_none()
        if not inferred and te.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == te.lr_id))).scalar_one_or_none()
        te.issuing_office_id = inferred or hq_id

    null_advs = (await db.execute(select(TripAdvance).where(TripAdvance.issuing_office_id.is_(None)))).scalars().all()
    for ta in null_advs:
        inferred = None
        if ta.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == ta.hire_challan_id))).scalar_one_or_none()
        if not inferred and ta.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == ta.lr_id))).scalar_one_or_none()
        ta.issuing_office_id = inferred or hq_id

    null_fexps = (await db.execute(select(FastagExpense).where(FastagExpense.issuing_office_id.is_(None)))).scalars().all()
    for fe in null_fexps:
        inferred = None
        if fe.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == fe.hire_challan_id))).scalar_one_or_none()
        if not inferred and fe.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == fe.lr_id))).scalar_one_or_none()
        if not inferred and fe.trip_expense_id:
            inferred = (await db.execute(select(TripExpense.issuing_office_id).where(TripExpense.id == fe.trip_expense_id))).scalar_one_or_none()
        fe.issuing_office_id = inferred or hq_id

    await db.flush()

    # --- 4. Accounting Vouchers, LedgerEntries, BillAllocations, EInvoices, BRS ---
    null_vouchers = (await db.execute(select(Voucher).where(Voucher.issuing_office_id.is_(None)))).scalars().all()
    for v in null_vouchers:
        inferred = None
        if v.lr_id:
            inferred = (await db.execute(select(LR.issuing_office_id).where(LR.id == v.lr_id))).scalar_one_or_none()
        if not inferred and v.hire_challan_id:
            inferred = (await db.execute(select(HireChallan.issuing_office_id).where(HireChallan.id == v.hire_challan_id))).scalar_one_or_none()
        if not inferred and v.company_bank_account_id:
            inferred = (await db.execute(select(CompanyBankAccount.issuing_office_id).where(CompanyBankAccount.id == v.company_bank_account_id))).scalar_one_or_none()
        v.issuing_office_id = inferred or hq_id

    await db.flush()

    null_le = (await db.execute(select(LedgerEntry).where(LedgerEntry.issuing_office_id.is_(None)))).scalars().all()
    for le in null_le:
        inferred = (await db.execute(select(Voucher.issuing_office_id).where(Voucher.id == le.voucher_id))).scalar_one_or_none()
        le.issuing_office_id = inferred or hq_id

    await db.flush()

    null_ba = (await db.execute(select(BillAllocation).where(BillAllocation.issuing_office_id.is_(None)))).scalars().all()
    for ba in null_ba:
        inferred = None
        if ba.voucher_id:
            inferred = (await db.execute(select(Voucher.issuing_office_id).where(Voucher.id == ba.voucher_id))).scalar_one_or_none()
        if not inferred and ba.ledger_entry_id:
            inferred = (await db.execute(select(LedgerEntry.issuing_office_id).where(LedgerEntry.id == ba.ledger_entry_id))).scalar_one_or_none()
        ba.issuing_office_id = inferred or hq_id

    null_einv = (await db.execute(select(EInvoiceRecord).where(EInvoiceRecord.issuing_office_id.is_(None)))).scalars().all()
    for ei in null_einv:
        inferred = (await db.execute(select(Voucher.issuing_office_id).where(Voucher.id == ei.voucher_id))).scalar_one_or_none()
        ei.issuing_office_id = inferred or hq_id

    null_bsi = (await db.execute(select(BankStatementImport).where(BankStatementImport.issuing_office_id.is_(None)))).scalars().all()
    for bsi in null_bsi:
        inferred = None
        if bsi.company_bank_account_id:
            inferred = (await db.execute(select(CompanyBankAccount.issuing_office_id).where(CompanyBankAccount.id == bsi.company_bank_account_id))).scalar_one_or_none()
        bsi.issuing_office_id = inferred or hq_id

    await db.flush()

    null_bsl = (await db.execute(select(BankStatementLine).where(BankStatementLine.issuing_office_id.is_(None)))).scalars().all()
    for bsl in null_bsl:
        inferred = (await db.execute(select(BankStatementImport.issuing_office_id).where(BankStatementImport.id == bsl.import_id))).scalar_one_or_none()
        bsl.issuing_office_id = inferred or hq_id

    # --- 5. Masters & Fleet & Misc NULL backfills to Head Office ---
    for model_cls in (
        BillingClient, Consignee, Consigner, Location, Vendor,
        Industry, GroupCompany, Unit, MethodOfPacking, LoadType,
        VehicleOwner, Driver, MarketVehicle, CompanyVehicle,
        FastagCooldown, FastagWalletTransaction, SimWalletTransaction, TaxApiTransaction,
        VehicleDocument, VehicleHealthRecord, TyreRecord, RepairServiceRecord,
        EmployeeMaster, PrimaryGroup, GroupInPrimary, SubgroupInGroup,
        ChargeHead, TaxCategory, AdminSetting, StaffEmailRecipient,
        AIOperationIdempotency, MasterAlias,
    ):
        await db.execute(
            update(model_cls).where(model_cls.issuing_office_id.is_(None)).values(issuing_office_id=hq_id)
        )

    # CompanySetting & EmailSetting: assign existing un-scoped singleton row to HQ
    await db.execute(
        update(CompanySetting).where(CompanySetting.issuing_office_id.is_(None)).values(issuing_office_id=hq_id)
    )
    await db.execute(
        update(EmailSetting).where(EmailSetting.issuing_office_id.is_(None)).values(issuing_office_id=hq_id)
    )

    # Party Accounts -> assign to the party's issuing_office_id before fallback to HQ
    null_accs = (await db.execute(select(Account).where(Account.issuing_office_id.is_(None)))).scalars().all()
    for acc in null_accs:
        inferred = None
        ref_t = (acc.reference_type or "").upper()
        ref_id = acc.reference_id
        if ref_t == "BILLING_CLIENT" and ref_id:
            inferred = (await db.execute(select(BillingClient.issuing_office_id).where(BillingClient.id == ref_id))).scalar_one_or_none()
        elif ref_t == "VENDOR" and ref_id:
            inferred = (await db.execute(select(Vendor.issuing_office_id).where(Vendor.id == ref_id))).scalar_one_or_none()
        elif ref_t == "DRIVER" and ref_id:
            inferred = (await db.execute(select(Driver.issuing_office_id).where(Driver.id == ref_id))).scalar_one_or_none()
        elif ref_t == "EMPLOYEE" and ref_id:
            inferred = (await db.execute(select(EmployeeMaster.issuing_office_id).where(EmployeeMaster.id == ref_id))).scalar_one_or_none()
        elif ref_t == "COMPANY_VEHICLE" and ref_id:
            inferred = (await db.execute(select(CompanyVehicle.issuing_office_id).where(CompanyVehicle.id == ref_id))).scalar_one_or_none()
        acc.issuing_office_id = inferred or hq_id

    await db.flush()

    # --- 6. Seed isolated settings & COA for every branch & remap cross-branch voucher account FKs ---
    for br in branches:
        await ensure_office_settings_and_coa(db, br, source_office_id=hq_id)
        if br.id != hq_id:
            # Map any HQ system accounts still referenced by this branch's LedgerEntries / CompanyBankAccounts
            branch_accs = (await db.execute(
                select(Account).where(Account.issuing_office_id == br.id)
            )).scalars().all()
            code_to_branch_acc = {a.code: a.id for a in branch_accs if a.code}

            # Remap LedgerEntries belonging to this branch that still point to an Account from another office
            le_rows = (await db.execute(
                select(LedgerEntry, Account.code, Account.issuing_office_id)
                .join(Account, LedgerEntry.account_id == Account.id)
                .where(
                    LedgerEntry.issuing_office_id == br.id,
                    Account.issuing_office_id != br.id,
                )
            )).all()
            for le, old_code, _ in le_rows:
                if old_code and old_code in code_to_branch_acc:
                    le.account_id = code_to_branch_acc[old_code]

            # Remap CompanyBankAccounts belonging to this branch
            cba_rows = (await db.execute(
                select(CompanyBankAccount, Account.code, Account.issuing_office_id)
                .join(Account, CompanyBankAccount.account_id == Account.id)
                .where(
                    CompanyBankAccount.issuing_office_id == br.id,
                    Account.issuing_office_id != br.id,
                )
            )).all()
            for cba, old_code, _ in cba_rows:
                if old_code and old_code in code_to_branch_acc:
                    cba.account_id = code_to_branch_acc[old_code]

    await db.flush()
    return stats

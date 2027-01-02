from datetime import date
from decimal import Decimal
import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.modules.accounts import master_ledger_service
from app.modules.reports import service as reports_service
from app.modules.statements import opening_balance_service, schemas as ob_schemas, service as statements_service
from app.tenant_db.base import TenantBase
import app.tenant_db.models as models


async def _seed_chart_and_masters(session: AsyncSession):
    b1 = models.Branch(id=1, code="DEL", name="Delhi HQ", is_head_office=True, is_active=True)
    session.add(b1)
    await session.flush()

    pgs = [
        (1, "ASSET", "Assets", "DEBIT"),
        (2, "LIABILITY", "Liabilities", "CREDIT"),
        (3, "EQUITY", "Equity & Capital", "CREDIT"),
        (4, "INCOME", "Income / Revenue", "CREDIT"),
        (5, "EXPENSE", "Expenses", "DEBIT"),
    ]
    for pid, code, name, nat in pgs:
        session.add(models.PrimaryGroup(id=pid, code=code, name=name, nature=nat, issuing_office_id=1))
    await session.flush()

    grps = [
        (1, 1, "FA", "Fixed Assets"),
        (2, 1, "CASH", "Cash-in-hand"),
        (3, 1, "BANK", "Bank Accounts"),
        (4, 1, "DEBTORS", "Sundry Debtors"),
        (5, 1, "LOANS_ADV_ASSET", "Loans & Advances (Asset)"),
        (6, 1, "STOCK", "Stock-in-Hand"),
        (7, 2, "CREDITORS", "Sundry Creditors"),
        (8, 2, "SECURED_LOANS", "Secured Loans"),
        (9, 2, "TAX", "Duties & Taxes"),
        (10, 3, "CAPITAL_GRP", "Capital Account"),
        (11, 3, "RESERVES_SURPLUS", "Reserves & Surplus"),
        (12, 4, "REV_DIRECT", "Direct Income"),
        (13, 5, "EXP_DIRECT", "Direct Expenses"),
    ]
    for gid, pgid, code, name in grps:
        session.add(models.GroupInPrimary(id=gid, primary_group_id=pgid, code=code, name=name, issuing_office_id=1))
    await session.flush()

    client = models.BillingClient(id=1, name="Acme Logistics", code="BC_0001", issuing_office_id=1, is_active=True)
    vendor = models.Vendor(id=1, name="Sharma Fleet Agency", issuing_office_id=1, is_active=True)
    driver = models.Driver(id=1, name="Ramesh Kumar", phone="9876543210", issuing_office_id=1, is_active=True)
    user = models.User(id=1, email="ca@panther.local", full_name="Chief Accountant", password_hash="x", role="ADMIN", is_active=True)
    session.add_all([client, vendor, driver, user])
    await session.flush()

    accs = [
        models.Account(id=1, name="Trucks & Trailers", code="ACC_FLEET_VEHICLES", group_id=1, issuing_office_id=1),
        models.Account(id=2, name="Accumulated Depreciation Account", code="ACC_ACCUMULATED_DEP", group_id=1, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=3, name="Cash-in-hand", code="ACC_CASH", group_id=2, issuing_office_id=1),
        models.Account(id=4, name="HDFC Current A/c", code="BANK_HDFC_01", group_id=3, issuing_office_id=1),
        models.Account(id=5, name="Acme Logistics", code="BC_0001", group_id=4, billing_client_id=1, issuing_office_id=1),
        models.Account(id=6, name="Driver - Ramesh Kumar", code="DRV_0001", group_id=5, driver_id=1, issuing_office_id=1),
        models.Account(id=7, name="Diesel & Spares Inventory", code="ACC_STOCK_INVENTORY", group_id=6, issuing_office_id=1),
        models.Account(id=8, name="Sharma Fleet Agency", code="VEND_0001", group_id=7, vendor_id=1, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=9, name="Tata Finance Vehicle Loan", code="ACC_VEHICLE_LOAN", group_id=8, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=10, name="TDS Payable u/s 194C", code="ACC_TDS_PAYABLE_194C", group_id=9, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=11, name="Proprietor Capital Account", code="ACC_CAPITAL", group_id=10, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=12, name="Retained Earnings / Reserves & Surplus", code="ACC_RETAINED_EARNINGS", group_id=11, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=13, name="Freight Revenue", code="ACC_FREIGHT_REV", group_id=12, issuing_office_id=1, opening_balance_type="CR"),
        models.Account(id=14, name="Truck Hire Expense", code="ACC_TRUCK_HIRE_EXP", group_id=13, issuing_office_id=1, opening_balance_type="DR"),
    ]
    session.add_all(accs)
    await session.flush()

    bank = models.CompanyBankAccount(
        id=1,
        issuing_office_id=1,
        bank_name="HDFC Bank",
        account_holder_name="Panther Logistics",
        account_number="50200012345678",
        ifsc_code="HDFC0000123",
        account_type="CURRENT",
        ledger_name="HDFC Current A/c",
        account_id=4,
        opening_balance=Decimal("0.00"),
        is_active=True,
    )
    session.add(bank)
    await session.commit()
    return user


@pytest.mark.asyncio
async def test_opening_balance_bulk_entry_validations_and_full_engine_integration():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    try:
      async with sm() as session:
        user = await _seed_chart_and_masters(session)

        # 1. Unbalanced post must be blocked under double-entry rules
        with pytest.raises(HTTPException) as exc:
            await opening_balance_service.bulk_save_opening_balances(
                session,
                ob_schemas.OpeningBalanceBulkSaveRequest(
                    financial_year="2025-2026",
                    accounting_framework="ICAI_AS",
                    entity_type="PROPRIETORSHIP",
                    entries=[
                        ob_schemas.OpeningBalanceLineInput(account_id=3, opening_balance=Decimal("50000.00"), opening_balance_type="DR"),
                        ob_schemas.OpeningBalanceLineInput(account_id=11, opening_balance=Decimal("40000.00"), opening_balance_type="CR"),
                    ],
                ),
                office_id=1,
                user=user,
            )
        assert exc.value.status_code == 400
        assert "debit" in exc.value.detail.lower() or "match" in exc.value.detail.lower()
        await session.rollback()
        await session.refresh(user)

        # 2. Cash negative (CR) balance blocked
        with pytest.raises(HTTPException) as exc_cash:
            await opening_balance_service.bulk_save_opening_balances(
                session,
                ob_schemas.OpeningBalanceBulkSaveRequest(
                    financial_year="2025-2026",
                    entries=[
                        ob_schemas.OpeningBalanceLineInput(account_id=3, opening_balance=Decimal("10000.00"), opening_balance_type="CR"),
                        ob_schemas.OpeningBalanceLineInput(account_id=1, opening_balance=Decimal("10000.00"), opening_balance_type="DR"),
                    ],
                ),
                office_id=1,
                user=user,
            )
        assert exc_cash.value.status_code == 400
        await session.rollback()
        await session.refresh(user)

        # 3. Nominal account in FY_OPENING blocked; permitted in MID_YEAR_MIGRATION
        val_nominal = await opening_balance_service.validate_opening_balances_payload(
            session,
            ob_schemas.OpeningBalanceBulkSaveRequest(
                financial_year="2025-2026",
                entry_mode="FY_OPENING",
                entries=[
                    ob_schemas.OpeningBalanceLineInput(account_id=14, opening_balance=Decimal("5000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=13, opening_balance=Decimal("5000.00"), opening_balance_type="CR"),
                ],
            ),
            office_id=1,
        )
        assert not val_nominal.can_post
        assert any(i.code == "NOMINAL_OPENING_NOT_ALLOWED" and i.severity == "ERROR" for i in val_nominal.issues)

        val_midyear = await opening_balance_service.validate_opening_balances_payload(
            session,
            ob_schemas.OpeningBalanceBulkSaveRequest(
                financial_year="2025-2026",
                entry_mode="MID_YEAR_MIGRATION",
                entries=[
                    ob_schemas.OpeningBalanceLineInput(account_id=14, opening_balance=Decimal("5000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=13, opening_balance=Decimal("5000.00"), opening_balance_type="CR"),
                ],
            ),
            office_id=1,
        )
        assert val_midyear.can_post

        # 4. Complete Balanced Opening Balance across all categories
        # DR = Trucks 10,00,000 + Cash 50,000 + HDFC 2,50,000 + Debtor 1,80,000 + Driver Adv 20,000 + Stock 1,00,000 = 16,00,000
        # CR = Accum Dep 2,00,000 + Creditor 90,000 + Vehicle Loan 5,00,000 + TDS 10,000 + Capital 8,00,000 = 16,00,000
        saved = await opening_balance_service.bulk_save_opening_balances(
            session,
            ob_schemas.OpeningBalanceBulkSaveRequest(
                financial_year="2025-2026",
                entry_mode="FY_OPENING",
                accounting_framework="ICAI_AS",
                entity_type="PROPRIETORSHIP",
                reason="Initial FY 2025-26 Opening Balances",
                entries=[
                    ob_schemas.OpeningBalanceLineInput(account_id=1, opening_balance=Decimal("1000000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=2, opening_balance=Decimal("200000.00"), opening_balance_type="CR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=3, opening_balance=Decimal("50000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=4, opening_balance=Decimal("250000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=5, opening_balance=Decimal("180000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=6, opening_balance=Decimal("20000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=7, opening_balance=Decimal("100000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=8, opening_balance=Decimal("90000.00"), opening_balance_type="CR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=9, opening_balance=Decimal("500000.00"), opening_balance_type="CR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=10, opening_balance=Decimal("10000.00"), opening_balance_type="CR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=11, opening_balance=Decimal("800000.00"), opening_balance_type="CR"),
                ],
            ),
            office_id=1,
            user=user,
        )
        await session.commit()

        assert saved.is_balanced is True
        assert saved.total_debit == Decimal("1600000.00")
        assert saved.total_credit == Decimal("1600000.00")
        assert saved.difference == Decimal("0.00")
        assert len(saved.category_summary) >= 8

        # Verify NO duplicate Vouchers or LedgerEntry rows were created by opening balances
        v_cnt = (await session.execute(select(func.count(models.Voucher.id)))).scalar_one()
        le_cnt = (await session.execute(select(func.count(models.LedgerEntry.id)))).scalar_one()
        assert v_cnt == 0 and le_cnt == 0

        # Verify Trial Balance matches Opening Balance Totals exactly
        tb = await reports_service.get_trial_balance(session, as_of_date=date(2025, 4, 1), office_id=1)
        assert tb.is_balanced is True
        assert tb.total_debit == Decimal("1600000.00")
        assert tb.total_credit == Decimal("1600000.00")
        assert tb.difference == Decimal("0.00")

        # Verify Balance SheetAssets == Liabilities + Equity
        bs = await reports_service.get_balance_sheet(session, as_of_date=date(2025, 4, 1), office_id=1)
        assert bs.is_balanced is True
        assert bs.difference == Decimal("0.00")
        # Net Fixed Assets = 10,00,000 - 2,00,000 = 8,00,000; Current Assets = 50k+250k+180k+20k+100k = 6,00,000 -> Total Assets = 14,00,000
        assert bs.total_assets == Decimal("1400000.00")
        assert bs.total_liabilities_and_equity == Decimal("1400000.00")

        # Verify Account Ledger, Bank Book, Client/Vendor/Driver/Duties Ledgers, and O/S Statements
        acc_ledger = await reports_service.get_account_ledger(session, account_id=4, from_date=date(2025, 4, 1), to_date=date(2026, 3, 31), office_id=1)
        assert acc_ledger.opening_balance == Decimal("250000.00")
        assert acc_ledger.opening_balance_type == "DR"
        assert acc_ledger.closing_balance == Decimal("250000.00")

        bank_recon = await reports_service.get_bank_reconciliation(session, bank_account_id=4, as_of_date=date(2025, 4, 1), office_id=1)
        assert bank_recon.balance_as_per_books == Decimal("250000.00")

        bank_list = await master_ledger_service.list_company_bank_account_ledgers(session, office_id=1)
        assert all(r.account_number != "CASH" for r in bank_list)
        hdfc_row = bank_list[0]
        cash_list = await master_ledger_service.list_cash_account_ledgers(session, office_id=1)
        cash_row = next(r for r in cash_list if r.code == "ACC_CASH")
        assert hdfc_row.current_balance == Decimal("250000.00")
        assert cash_row.current_balance == Decimal("50000.00")

        client_list = await master_ledger_service.list_billing_client_ledgers(session, office_id=1)
        assert client_list[0].opening_balance == Decimal("180000.00")
        assert client_list[0].outstanding_balance == Decimal("180000.00")

        vendor_list = await master_ledger_service.list_vendor_ledgers(session, office_id=1)
        assert vendor_list[0].opening_balance == Decimal("90000.00")
        assert vendor_list[0].outstanding_payable == Decimal("90000.00")

        driver_list = await master_ledger_service.list_driver_ledgers(session, office_id=1)
        assert driver_list[0].opening_balance == Decimal("20000.00")
        assert driver_list[0].current_balance == Decimal("20000.00")

        tax_list = await master_ledger_service.list_duties_and_taxes_ledgers(session, office_id=1)
        tds_row = next(r for r in tax_list if r.code == "ACC_TDS_PAYABLE_194C")
        assert tds_row.opening_balance == Decimal("10000.00")
        assert tds_row.current_balance == Decimal("10000.00")

        os_dr = await statements_service.get_os_debtor(session, as_of_date=date(2025, 4, 1), office_id=1)
        os_cr = await statements_service.get_os_creditor(session, as_of_date=date(2025, 4, 1), office_id=1)
        assert os_dr.total_outstanding == Decimal("180000.00")
        assert os_cr.total_outstanding == Decimal("90000.00")

        # Verify Audit Trail recorded every changed account
        audits = await opening_balance_service.list_opening_balance_audits(session, financial_year="2025-2026", office_id=1)
        assert len(audits) == 11
        assert all(a.action == "BULK_SAVE" for a in audits)
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_financial_year_carry_forward_and_ind_as_vs_icai_as_closing_lock():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    try:
      async with sm() as session:
        user = await _seed_chart_and_masters(session)

        # Opening Balances for FY 2025-2026: HDFC 2,00,000 DR = Capital 2,00,000 CR
        await opening_balance_service.bulk_save_opening_balances(
            session,
            ob_schemas.OpeningBalanceBulkSaveRequest(
                financial_year="2025-2026",
                accounting_framework="IND_AS_SCH_III_DIV_II",
                entity_type="COMPANY_INDAS",
                entries=[
                    ob_schemas.OpeningBalanceLineInput(account_id=4, opening_balance=Decimal("200000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceLineInput(account_id=11, opening_balance=Decimal("200000.00"), opening_balance_type="CR"),
                ],
            ),
            office_id=1,
            user=user,
        )

        # FY 2025-2026 Operations:
        # 1. Revenue Invoice ₹1,00,000 -> Client A DR 1,00,000 / Freight Revenue CR 1,00,000
        # 2. Direct Expense ₹40,000 -> Truck Hire Exp DR 40,000 / HDFC Bank CR 40,000
        # Net Profit = ₹60,000 CR!
        v1 = models.Voucher(
            id=1, voucher_number="INV-2526-1", voucher_type="TRANSPORT_INVOICE", voucher_date=date(2025, 10, 15),
            financial_year="2025-2026", total_amount=Decimal("100000.00"), net_amount=Decimal("100000.00"),
            billing_client_id=1, issuing_office_id=1, is_void=False,
        )
        v2 = models.Voucher(
            id=2, voucher_number="EXP-2526-1", voucher_type="PAYMENT_VOUCHER", voucher_date=date(2025, 11, 20),
            financial_year="2025-2026", total_amount=Decimal("40000.00"), net_amount=Decimal("40000.00"),
            issuing_office_id=1, is_void=False,
        )
        session.add_all([v1, v2])
        await session.flush()
        session.add_all([
            models.LedgerEntry(voucher_id=1, account_id=5, entry_date=date(2025, 10, 15), debit_amount=Decimal("100000.00"), credit_amount=Decimal("0.00"), issuing_office_id=1),
            models.LedgerEntry(voucher_id=1, account_id=13, entry_date=date(2025, 10, 15), debit_amount=Decimal("0.00"), credit_amount=Decimal("100000.00"), issuing_office_id=1),
            models.LedgerEntry(voucher_id=2, account_id=14, entry_date=date(2025, 11, 20), debit_amount=Decimal("40000.00"), credit_amount=Decimal("0.00"), issuing_office_id=1),
            models.LedgerEntry(voucher_id=2, account_id=4, entry_date=date(2025, 11, 20), debit_amount=Decimal("0.00"), credit_amount=Decimal("40000.00"), issuing_office_id=1),
        ])
        await session.commit()

        # Dry-run under IND_AS_SCH_III_DIV_II -> Profit ₹60,000 must go to Retained Earnings / Reserves & Surplus (id=12), NOT Proprietor Capital
        cf_dry = await opening_balance_service.carry_forward_financial_year(
            session,
            ob_schemas.CarryForwardRequest(
                from_financial_year="2025-2026",
                to_financial_year="2026-2027",
                accounting_framework="IND_AS_SCH_III_DIV_II",
                entity_type="COMPANY_INDAS",
                close_source_fy=True,
                dry_run=True,
            ),
            office_id=1,
            user=user,
        )
        assert cf_dry.is_balanced is True
        assert cf_dry.posted is False
        assert cf_dry.net_profit_transferred == Decimal("60000.00")
        assert cf_dry.profit_transfer_type == "CR"
        assert "retained earnings" in cf_dry.profit_transfer_account_name.lower()

        # Also verify ICAI_AS (Proprietorship) transfers profit to Capital Account (id=11)
        cf_prop = await opening_balance_service.carry_forward_financial_year(
            session,
            ob_schemas.CarryForwardRequest(
                from_financial_year="2025-2026",
                to_financial_year="2026-2027",
                accounting_framework="ICAI_AS",
                entity_type="PROPRIETORSHIP",
                close_source_fy=False,
                dry_run=True,
            ),
            office_id=1,
            user=user,
        )
        assert "capital" in cf_prop.profit_transfer_account_name.lower()

        # Post IND_AS carry-forward with source FY closure!
        cf_post = await opening_balance_service.carry_forward_financial_year(
            session,
            ob_schemas.CarryForwardRequest(
                from_financial_year="2025-2026",
                to_financial_year="2026-2027",
                accounting_framework="IND_AS_SCH_III_DIV_II",
                entity_type="COMPANY_INDAS",
                close_source_fy=True,
                dry_run=False,
            ),
            office_id=1,
            user=user,
        )
        await session.commit()
        assert cf_post.posted is True
        assert cf_post.total_debit == Decimal("260000.00")   # HDFC 1,60,000 + Debtor 1,00,000
        assert cf_post.total_credit == Decimal("260000.00")  # Capital 2,00,000 + Retained Earnings 60,000

        # Closed FY 2025-2026 must block mutations!
        with pytest.raises(HTTPException) as exc_closed:
            await opening_balance_service.bulk_save_opening_balances(
                session,
                ob_schemas.OpeningBalanceBulkSaveRequest(
                    financial_year="2025-2026",
                    entries=[ob_schemas.OpeningBalanceLineInput(account_id=4, opening_balance=Decimal("999.00"), opening_balance_type="DR")],
                ),
                office_id=1,
                user=user,
            )
        assert exc_closed.value.status_code == 400
        assert "closed" in exc_closed.value.detail.lower()
        await session.rollback()

        # Verify FY 2026-2027 Opening Trial Balance & P&L (nominal reset to 0!) & Balance Sheet without double counting 2025-26 transactions!
        tb_2627 = await reports_service.get_trial_balance(session, as_of_date=date(2026, 4, 15), office_id=1)
        assert tb_2627.is_balanced is True
        assert tb_2627.total_debit == Decimal("260000.00")
        assert tb_2627.total_credit == Decimal("260000.00")
        assert tb_2627.difference == Decimal("0.00")

        pnl_2627 = await reports_service.get_profit_and_loss(session, from_date=None, to_date=date(2026, 4, 15), office_id=1)
        assert pnl_2627.net_profit == Decimal("0.00")

        bs_2627 = await reports_service.get_balance_sheet(session, as_of_date=date(2026, 4, 15), office_id=1)
        assert bs_2627.is_balanced is True
        assert bs_2627.total_assets == Decimal("260000.00")

        # Bank ledger detail in FY 2026-2027 starts cleanly at ₹1,60,000 DR (2,00,000 - 40,000), zero duplicate 2025-26 entries
        hdfc_detail = await reports_service.get_account_ledger(session, account_id=4, from_date=date(2026, 4, 1), to_date=date(2027, 3, 31), office_id=1)
        assert hdfc_detail.opening_balance == Decimal("160000.00")
        assert hdfc_detail.closing_balance == Decimal("160000.00")
        assert len(hdfc_detail.transactions) == 0

        # Meanwhile FY 2025-2026 historical reports remain intact!
        pnl_2526 = await reports_service.get_profit_and_loss(session, from_date=date(2025, 4, 1), to_date=date(2026, 3, 31), office_id=1)
        assert pnl_2526.net_profit == Decimal("60000.00")
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_opening_balance_migration_import_and_csv_exports():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)
    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    try:
      async with sm() as session:
        user = await _seed_chart_and_masters(session)

        # Dry run with 1 unmatched row
        dry = await opening_balance_service.import_opening_balances(
            session,
            ob_schemas.OpeningBalanceImportRequest(
                financial_year="2025-2026",
                entry_mode="MID_YEAR_MIGRATION",
                dry_run=True,
                rows=[
                    ob_schemas.OpeningBalanceImportRow(account_code="ACC_CASH", opening_balance=Decimal("75000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceImportRow(account_code="ACC_CAPITAL", opening_balance=Decimal("75000.00"), opening_balance_type="CR"),
                    ob_schemas.OpeningBalanceImportRow(account_code="NO_SUCH_LEDGER", opening_balance=Decimal("100.00"), opening_balance_type="DR"),
                ],
            ),
            office_id=1,
            user=user,
        )
        assert dry.matched_count == 2
        assert len(dry.unmatched_rows) == 1
        assert dry.posted is False

        # Live import commit
        committed = await opening_balance_service.import_opening_balances(
            session,
            ob_schemas.OpeningBalanceImportRequest(
                financial_year="2025-2026",
                entry_mode="FY_OPENING",
                dry_run=False,
                rows=[
                    ob_schemas.OpeningBalanceImportRow(account_code="ACC_CASH", opening_balance=Decimal("75000.00"), opening_balance_type="DR"),
                    ob_schemas.OpeningBalanceImportRow(account_code="ACC_CAPITAL", opening_balance=Decimal("75000.00"), opening_balance_type="CR"),
                ],
            ),
            office_id=1,
            user=user,
        )
        await session.commit()
        assert committed.posted is True
        assert committed.is_balanced is True

        # Verify all 4 CSV report exports
        for rtype in ("SUMMARY", "LEDGER_WISE", "DIFFERENCE", "AUDIT"):
            fname, csv_text = await opening_balance_service.export_opening_balance_csv(
                session, report_type=rtype, financial_year="2025-2026", office_id=1
            )
            assert fname.endswith(".csv")
            assert len(csv_text.splitlines()) >= 2
    finally:
        await engine.dispose()

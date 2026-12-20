from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.modules.reports import service as reports_service
from app.tenant_db.base import TenantBase
import app.tenant_db.models as models


@pytest.mark.asyncio
async def test_branch_wise_trial_balance_pnl_and_schedule3_balance_sheet(monkeypatch):
    """
    Verify branch-wise and consolidated Trial Balance, P&L, and Balance Sheet:
    - Vouchers in Branch 1 touching an unscoped (issuing_office_id=None) account still tie out
    - Nominal opening balances flow into P&L (from_date=None) and Balance Sheet identically to TB
    - Schedule III contra/abnormal balances (GST Input DR, Vendor Advance DR, Customer Advance CR,
      Accumulated Depreciation CR) classify properly and Assets == Liabilities + Equity
    - Consolidated (office_id=None) merges primary groups without duplicating headers
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with sm() as session:
        b1 = models.Branch(id=1, code="DEL", name="Delhi HQ", is_head_office=True, is_active=True)
        b2 = models.Branch(id=2, code="MUM", name="Mumbai", is_head_office=False, is_active=True)
        session.add_all([b1, b2])
        await session.flush()

        # Primary groups for Branch 1 and Branch 2
        pg_specs = [
            (1, "ASSET", "Assets", "DEBIT", 1),
            (2, "LIABILITY", "Liabilities", "CREDIT", 1),
            (3, "EQUITY", "Equity & Capital", "CREDIT", 1),
            (4, "INCOME", "Income / Revenue", "CREDIT", 1),
            (5, "EXPENSE", "Expenses", "DEBIT", 1),
            (6, "ASSET", "Assets", "DEBIT", 2),
            (7, "LIABILITY", "Liabilities", "CREDIT", 2),
            (8, "EQUITY", "Equity & Capital", "CREDIT", 2),
            (9, "INCOME", "Income / Revenue", "CREDIT", 2),
            (10, "EXPENSE", "Expenses", "DEBIT", 2),
        ]
        for pid, code, name, nat, oid in pg_specs:
            session.add(models.PrimaryGroup(id=pid, code=code, name=name, nature=nat, issuing_office_id=oid))

        grp_specs = [
            (1, 1, "CASH", "Cash-in-hand", 1),
            (2, 1, "FA", "Fixed Assets", 1),
            (3, 1, "DEBTORS", "Sundry Debtors", 1),
            (4, 2, "CREDITORS", "Sundry Creditors", 1),
            (5, 2, "TAX", "Duties & Taxes", 1),
            (6, 3, "CAPITAL_GRP", "Capital Account", 1),
            (7, 4, "REV_DIRECT", "Direct Income", 1),
            (8, 5, "EXP_DIRECT", "Direct Expenses", 1),
            (9, 6, "CASH", "Cash-in-hand", 2),
            (10, 8, "CAPITAL_GRP", "Capital Account", 2),
            (11, 9, "REV_DIRECT", "Direct Income", 2),
        ]
        for gid, pgid, code, name, oid in grp_specs:
            session.add(models.GroupInPrimary(id=gid, primary_group_id=pgid, code=code, name=name, issuing_office_id=oid))
        await session.flush()

        # Branch 1 balanced opening balances:
        # Cash 50,000 DR + Fleet Vehicle 100,000 DR - Accum Dep 20,000 CR + Prior Expense OB 5,000 DR = Capital 135,000 CR
        b1_cash = models.Account(id=1, name="Cash Delhi", code="ACC_CASH", group_id=1, issuing_office_id=1, opening_balance=Decimal("50000.00"), opening_balance_type="DR")
        b1_fa = models.Account(id=2, name="Trucks", code="ACC_FLEET_VEHICLES", group_id=2, issuing_office_id=1, opening_balance=Decimal("100000.00"), opening_balance_type="DR")
        b1_dep = models.Account(id=3, name="Accumulated Depreciation Account", code="ACC_ACCUMULATED_DEP", group_id=2, issuing_office_id=1, opening_balance=Decimal("20000.00"), opening_balance_type="CR")
        b1_cap = models.Account(id=4, name="Capital Account", code="ACC_CAPITAL", group_id=6, issuing_office_id=1, opening_balance=Decimal("135000.00"), opening_balance_type="CR")
        b1_exp_ob = models.Account(id=5, name="Truck Hire Expense", code="ACC_TRUCK_HIRE_EXP", group_id=8, issuing_office_id=1, opening_balance=Decimal("5000.00"), opening_balance_type="DR")

        b1_debtor = models.Account(id=6, name="Client A", code="BC_0001", group_id=3, issuing_office_id=1)
        b1_creditor = models.Account(id=7, name="Vendor A", code="VEND_0001", group_id=4, issuing_office_id=1)
        b1_gst_in = models.Account(id=8, name="GST Input IGST", code="ACC_GST_IN_IGST", group_id=5, issuing_office_id=1)
        b1_tds = models.Account(id=9, name="TDS Payable 194C", code="ACC_TDS_PAYABLE_194C", group_id=5, issuing_office_id=1)
        b1_rev = models.Account(id=10, name="Freight Revenue", code="ACC_FREIGHT_REV", group_id=7, issuing_office_id=1)
        # Unscoped legacy driver account (issuing_office_id=None) used in Branch 1 voucher
        unscoped_drv = models.Account(id=11, name="Driver - Legacy", code="DRV_0001", group_id=1, issuing_office_id=None)

        # Branch 2 balanced accounts
        b2_cash = models.Account(id=12, name="Cash Mumbai", code="ACC_CASH_MUM", group_id=9, issuing_office_id=2, opening_balance=Decimal("25000.00"), opening_balance_type="DR")
        b2_cap = models.Account(id=13, name="Capital Mumbai", code="ACC_CAP_MUM", group_id=10, issuing_office_id=2, opening_balance=Decimal("25000.00"), opening_balance_type="CR")
        b2_rev = models.Account(id=14, name="Freight Revenue Mumbai", code="ACC_REV_MUM", group_id=11, issuing_office_id=2)

        session.add_all([
            b1_cash, b1_fa, b1_dep, b1_cap, b1_exp_ob,
            b1_debtor, b1_creditor, b1_gst_in, b1_tds, b1_rev, unscoped_drv,
            b2_cash, b2_cap, b2_rev,
        ])
        await session.flush()

        # Branch 1 Vouchers:
        # V1: Customer advance received into Cash -> Client A becomes CR 12,000
        v1 = models.Voucher(id=1, voucher_number="RV-1", voucher_type="RECEIPT_VOUCHER", voucher_date=date(2026, 4, 10), total_amount=Decimal("12000.00"), net_amount=Decimal("12000.00"), issuing_office_id=1, is_void=False)
        # V2: Purchase with GST Input IGST (1,800 DR), TDS Payable (200 CR), Truck Hire Expense (10,000 DR), Vendor A (11,600 CR)
        v2 = models.Voucher(id=2, voucher_number="PB-1", voucher_type="PURCHASE_BILL", voucher_date=date(2026, 4, 11), total_amount=Decimal("10000.00"), net_amount=Decimal("11600.00"), issuing_office_id=1, is_void=False)
        # V3: Advance paid to Vendor A (15,000 DR) from Cash -> Vendor A nets to DR 3,400!
        v3 = models.Voucher(id=3, voucher_number="PV-1", voucher_type="PAYMENT_VOUCHER", voucher_date=date(2026, 4, 12), total_amount=Decimal("15000.00"), net_amount=Decimal("15000.00"), issuing_office_id=1, is_void=False)
        # V4: Advance to legacy unscoped driver (4,000 DR) from Cash (4,000 CR)
        v4 = models.Voucher(id=4, voucher_number="ADV-1", voucher_type="TRIP_ADVANCE", voucher_date=date(2026, 4, 13), total_amount=Decimal("4000.00"), net_amount=Decimal("4000.00"), issuing_office_id=1, is_void=False)
        # V5: Freight Revenue (30,000 CR) to Cash (30,000 DR)
        v5 = models.Voucher(id=5, voucher_number="INV-1", voucher_type="TRANSPORT_INVOICE", voucher_date=date(2026, 4, 14), total_amount=Decimal("30000.00"), net_amount=Decimal("30000.00"), issuing_office_id=1, is_void=False)

        # Branch 2 Voucher:
        v6 = models.Voucher(id=6, voucher_number="INV-MUM-1", voucher_type="TRANSPORT_INVOICE", voucher_date=date(2026, 4, 15), total_amount=Decimal("8000.00"), net_amount=Decimal("8000.00"), issuing_office_id=2, is_void=False)

        v2.voucher_type = models.VoucherType.NORMAL_PURCHASE.value
        v2.balance_amount = Decimal("1000")
        v2.due_date = date(2026, 4, 20)
        session.add_all([v1, v2, v3, v4, v5, v6])
        await session.flush()

        session.add_all([
            # V1
            models.LedgerEntry(voucher_id=1, account_id=1, entry_date=date(2026, 4, 10), debit_amount=Decimal("12000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=1, account_id=6, entry_date=date(2026, 4, 10), debit_amount=Decimal("0.00"), credit_amount=Decimal("12000.00")),
            # V2
            models.LedgerEntry(voucher_id=2, account_id=5, entry_date=date(2026, 4, 11), debit_amount=Decimal("10000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=2, account_id=8, entry_date=date(2026, 4, 11), debit_amount=Decimal("1800.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=2, account_id=9, entry_date=date(2026, 4, 11), debit_amount=Decimal("0.00"), credit_amount=Decimal("200.00")),
            models.LedgerEntry(voucher_id=2, account_id=7, entry_date=date(2026, 4, 11), debit_amount=Decimal("0.00"), credit_amount=Decimal("11600.00")),
            # V3
            models.LedgerEntry(voucher_id=3, account_id=7, entry_date=date(2026, 4, 12), debit_amount=Decimal("15000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=3, account_id=1, entry_date=date(2026, 4, 12), debit_amount=Decimal("0.00"), credit_amount=Decimal("15000.00")),
            # V4 (unscoped driver account)
            models.LedgerEntry(voucher_id=4, account_id=11, entry_date=date(2026, 4, 13), debit_amount=Decimal("4000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=4, account_id=1, entry_date=date(2026, 4, 13), debit_amount=Decimal("0.00"), credit_amount=Decimal("4000.00")),
            # V5
            models.LedgerEntry(voucher_id=5, account_id=1, entry_date=date(2026, 4, 14), debit_amount=Decimal("30000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=5, account_id=10, entry_date=date(2026, 4, 14), debit_amount=Decimal("0.00"), credit_amount=Decimal("30000.00")),
            # V6 (Branch 2)
            models.LedgerEntry(voucher_id=6, account_id=12, entry_date=date(2026, 4, 15), debit_amount=Decimal("8000.00"), credit_amount=Decimal("0.00")),
            models.LedgerEntry(voucher_id=6, account_id=14, entry_date=date(2026, 4, 15), debit_amount=Decimal("0.00"), credit_amount=Decimal("8000.00")),
        ])
        await session.commit()

    async with sm() as session:
        ledger = await reports_service.get_account_ledger(session, account_id=7, office_id=1)
        assert {line.account_name for line in ledger.transactions[0].particulars} == {
            "Truck Hire Expense", "GST Input IGST", "TDS Payable 194C",
        }
        assert ledger.period_credit == 11600 and ledger.period_debit == 15000

        class ReportDate(date):
            @classmethod
            def today(cls):
                return cls(2026, 5, 1)

        monkeypatch.setattr(reports_service, "date", ReportDate)
        dashboard = await reports_service.get_account_dashboard(session, office_id=1)
        assert [(m.sales, m.purchases) for m in dashboard.trend] == [(30000, 11600), (0, 0)]
        assert dashboard.payables == dashboard.overdue_payables == 1000
        assert dashboard.inflow == 42000 and dashboard.outflow == 15000
        assert dashboard.cash == 77000

        # 1. Branch 1 Trial Balance
        tb1 = await reports_service.get_trial_balance(session, as_of_date=date(2026, 4, 30), office_id=1)
        assert tb1.is_balanced is True
        assert tb1.difference == Decimal("0.00")
        tb1_codes = {a.account_code for pg in tb1.primary_groups for g in pg.groups for a in g.accounts}
        assert "DRV_0001" in tb1_codes  # Unscoped account touched by Branch 1 voucher included
        assert "ACC_CASH_MUM" not in tb1_codes  # Branch 2 strictly excluded

        # 2. Branch 1 P&L (includes Truck Hire OB 5,000 + txn 10,000 = 15,000; Revenue = 30,000 -> Net Profit = 15,000)
        pnl1 = await reports_service.get_profit_and_loss(session, from_date=None, to_date=date(2026, 4, 30), office_id=1)
        assert pnl1.total_revenue == Decimal("30000.00")
        assert pnl1.total_expenses == Decimal("15000.00")
        assert pnl1.net_profit == Decimal("15000.00")

        # 3. Branch 1 Balance Sheet (Schedule III & exact tie-out)
        bs1 = await reports_service.get_balance_sheet(session, as_of_date=date(2026, 4, 30), office_id=1)
        assert bs1.is_balanced is True
        assert bs1.difference == Decimal("0.00")
        assert bs1.net_profit_transferred == Decimal("15000.00")
        assert bs1.total_assets == bs1.total_liabilities_and_equity

        asset_grp_names = {g.group_name for g in bs1.asset_groups}
        liab_grp_names = {g.group_name for g in bs1.liability_groups}
        assert "Duties & Taxes Receivable (GST Input / Credit)" in asset_grp_names
        assert "Advances to Vendors / Suppliers (Creditors Dr)" in asset_grp_names
        assert "Advances from Customers (Debtors Cr)" in liab_grp_names
        assert "Duties & Taxes" in liab_grp_names  # TDS Payable 200 CR
        fa_grp = next(g for g in bs1.asset_groups if g.group_name == "Fixed Assets")
        assert fa_grp.group_total == Decimal("80000.00")  # 100,000 - 20,000 Accum Dep

        # 4. Branch 2 Isolation
        tb2 = await reports_service.get_trial_balance(session, as_of_date=date(2026, 4, 30), office_id=2)
        bs2 = await reports_service.get_balance_sheet(session, as_of_date=date(2026, 4, 30), office_id=2)
        assert tb2.is_balanced is True
        assert tb2.total_debit == Decimal("33000.00")
        assert bs2.is_balanced is True
        assert bs2.total_assets == Decimal("33000.00")
        assert bs2.net_profit_transferred == Decimal("8000.00")

        # 5. Consolidated (All Offices)
        tb_all = await reports_service.get_trial_balance(session, as_of_date=date(2026, 4, 30), office_id=None)
        bs_all = await reports_service.get_balance_sheet(session, as_of_date=date(2026, 4, 30), office_id=None)
        assert tb_all.is_balanced is True
        assert bs_all.is_balanced is True
        assert len([pg for pg in tb_all.primary_groups if pg.primary_group_code == "ASSET"]) == 1
        assert bs_all.total_assets == bs1.total_assets + bs2.total_assets

    await engine.dispose()

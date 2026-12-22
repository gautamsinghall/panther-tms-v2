from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.cache import bump_tenant_cache_version, cache_get, cache_set, get_tenant_cache_version
from app.modules.accounts.service import get_vouchers
from app.modules.fleet.trip_service import get_trip_context_by_hc, get_trip_context_by_lr, list_trip_expenses
from app.modules.misc.schemas import AccountResponse
from app.modules.misc.service import get_accounts
from app.modules.transport.router import _build_hire_challan_response, _build_job_response, _build_lr_response
from app.modules.transport.service import get_all_hire_challans, get_all_jobs, get_all_lrs
from app.tenant_db.base import TenantBase
import app.tenant_db.models as models


@pytest.mark.asyncio
async def test_trip_expenses_no_n_plus_1_and_no_selectin_cascade():
    """
    Verify list_trip_expenses batches TripAdvance lookups (no N+1)
    and blocks cascading selectin trees on LR / HireChallan / Voucher.
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    queries: list[str] = []

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def _track(conn, cursor, stmt, params, ctx, executemany):
        if stmt.lstrip().upper().startswith("SELECT"):
            queries.append(stmt.splitlines()[0][:100])

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with sm() as session:
        branch = models.Branch(id=1, code="HQ", name="Head Office", is_head_office=True, is_active=True)
        vendor = models.Vendor(id=1, name="Vendor One", issuing_office_id=1, is_active=True)
        driver = models.Driver(id=1, name="Driver One", phone="9999999999", issuing_office_id=1, is_active=True)
        consigner = models.Consigner(id=1, name="Consigner One", code="CNG-1", issuing_office_id=1, is_active=True)
        consignee = models.Consignee(id=1, name="Consignee One", code="CNE-1", issuing_office_id=1, is_active=True)
        loc = models.Location(id=1, state="Delhi", city_name="New Delhi", issuing_office_id=1, is_active=True)
        client = models.BillingClient(id=1, name="Client One", issuing_office_id=1, is_active=True)
        session.add_all([branch, vendor, driver, consigner, consignee, loc, client])
        await session.flush()

        for i in range(1, 11):
            job = models.Job(
                id=i,
                job_number=f"JOB-2026-{i:04d}",
                job_date=date(2026, 4, i),
                consigner_id=consigner.id,
                consignee_id=consignee.id,
                origin_location_id=loc.id,
                destination_location_id=loc.id,
                billing_client_id=client.id,
                issuing_office_id=1,
            )
            session.add(job)
            await session.flush()

            lr = models.LR(
                id=i,
                job_id=job.id,
                lr_number=f"LR-2026-{i:04d}",
                lr_date=date(2026, 4, i),
                consigner_id=consigner.id,
                consignee_id=consignee.id,
                origin_location_id=loc.id,
                destination_location_id=loc.id,
                billing_customer_id=client.id,
                vehicle_source="COMPANY",
                vehicle_number=f"MH01AB{1000 + i}",
                driver_name="Driver One",
                driver_phone="9999999999",
                total_freight_amount=Decimal("10000.00"),
                issuing_office_id=1,
            )
            session.add(lr)
            await session.flush()

            hc = models.HireChallan(
                id=i,
                challan_number=f"HC-2026-{i:04d}",
                challan_date=date(2026, 4, i),
                lr_id=lr.id,
                vendor_id=vendor.id,
                driver_id=driver.id,
                vehicle_number=lr.vehicle_number,
                issuing_office_id=1,
            )
            session.add(hc)
            await session.flush()

            adv = models.TripAdvance(
                advance_number=f"ADV-2026-{i:04d}",
                issuing_office_id=1,
                lr_id=lr.id,
                hire_challan_id=hc.id,
                vendor_id=vendor.id,
                vehicle_number=lr.vehicle_number,
                driver_id=driver.id,
                advance_amount=Decimal("5000.00"),
                settled_amount=Decimal("0.00"),
                balance_due=Decimal("5000.00"),
                advance_date=date(2026, 4, i),
                status="OPEN",
                is_void=False,
            )
            te = models.TripExpense(
                expense_number=f"EXP-2026-{i:04d}",
                issuing_office_id=1,
                lr_id=lr.id,
                hire_challan_id=hc.id,
                vendor_id=vendor.id,
                driver_id=driver.id,
                vehicle_number=lr.vehicle_number,
                expense_category="DIESEL",
                amount=Decimal("3000.00"),
                expense_date=date(2026, 4, i),
                is_settlement=True,
                is_void=False,
            )
            session.add_all([adv, te])
            await session.flush()

            session.add(
                models.TripExpenseLine(
                    trip_expense_id=te.id,
                    lr_id=lr.id,
                    lr_number=lr.lr_number,
                    expense_category="DIESEL",
                    expense_amount=Decimal("3000.00"),
                )
            )
        await session.commit()

    # Warm up query path for :memory:
    async with sm() as session:
        await list_trip_expenses(session, office_id=1)

    async with sm() as session:
        queries.clear()
        res_all = await list_trip_expenses(session, office_id=1)
        count_10 = len(queries)
        assert len(res_all) == 10
        assert all(len(r.linked_advances) == 1 for r in res_all)

        queries.clear()
        res_2 = await list_trip_expenses(session, office_id=1, limit=2)
        count_2 = len(queries)
        assert len(res_2) == 2

        # Constant query count regardless of row count (no N+1) and no cascading LR.sim_trips/fastag_trips
        assert count_10 == count_2
        assert count_10 <= 12
        joined = "\n".join(queries)
        assert "transport_sim_trips" not in joined
        assert "transport_fastag_trips" not in joined
        assert "transport_pod_records" not in joined

    # Verify Job, LR, and HireChallan lists + serializers emit zero deferred queries or cascades
    async with sm() as session:
        queries.clear()
        jobs = await get_all_jobs(session, office_id=1, limit=5)
        assert len(jobs) == 5
        serialize_q_before = len(queries)
        job_resps = [_build_job_response(j) for j in jobs]
        assert len(queries) == serialize_q_before
        assert job_resps[0].consigner_code == "CNG-1"
        assert job_resps[0].consignee_code == "CNE-1"
        assert job_resps[0].vehicle_number is not None

        queries.clear()
        lrs = await get_all_lrs(session, office_id=1, limit=5)
        assert len(lrs) == 5
        serialize_lr_before = len(queries)
        lr_resps = [_build_lr_response(l) for l in lrs]
        assert len(queries) == serialize_lr_before
        assert lr_resps[0].consigner_name == "Consigner One"
        joined_lr = "\n".join(queries)
        assert "transport_sim_trips" not in joined_lr
        assert "transport_fastag_trips" not in joined_lr

        queries.clear()
        hcs = await get_all_hire_challans(session, office_id=1, limit=5)
        assert len(hcs) == 5
        serialize_hc_before = len(queries)
        hc_resps = [_build_hire_challan_response(c) for c in hcs]
        assert len(queries) == serialize_hc_before
        assert hc_resps[0].lr_number is not None
        assert len(queries) <= 5

    await engine.dispose()


@pytest.mark.asyncio
async def test_comma_separated_voucher_types_and_cache_versioning():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with sm() as session:
        for idx, vt in enumerate(["PAYMENT_VOUCHER", "PAYMENT_ATH", "PAYMENT_BTH", "RECEIPT_VOUCHER"], start=1):
            session.add(
                models.Voucher(
                    voucher_number=f"V-{idx:04d}",
                    voucher_type=vt,
                    voucher_date=date(2026, 4, 1),
                    total_amount=Decimal("100.00"),
                    net_amount=Decimal("100.00"),
                    is_void=False,
                )
            )
        await session.commit()

    async with sm() as session:
        vouchers = await get_vouchers(session, voucher_type="PAYMENT_VOUCHER,PAYMENT_ATH,PAYMENT_BTH")
        assert {v.voucher_type for v in vouchers} == {"PAYMENT_VOUCHER", "PAYMENT_ATH", "PAYMENT_BTH"}
        assert len(vouchers) == 3

    # Verify cache fallback + version invalidation
    scope = "test_perf_scope"
    v1 = await get_tenant_cache_version(scope)
    await cache_set(f"panther:{scope}:v{v1}:k", {"ok": True}, ttl_seconds=30)
    assert await cache_get(f"panther:{scope}:v{v1}:k") == {"ok": True}
    await bump_tenant_cache_version(scope)
    v2 = await get_tenant_cache_version(scope)
    assert v2 == v1 + 1

    await engine.dispose()


@pytest.mark.asyncio
async def test_trip_context_lite_and_driver_account_provisioning():
    """
    Verify get_accounts provisions/heals office-scoped driver ledger accounts with driver_id
    and get_trip_context_by_lr / get_trip_context_by_hc(lite=True) avoid selectin cascades.
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    queries: list[str] = []

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def _track(conn, cursor, stmt, params, ctx, executemany):
        if stmt.lstrip().upper().startswith("SELECT"):
            queries.append(stmt.splitlines()[0][:120])

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with sm() as session:
        branch = models.Branch(id=1, code="HQ", name="Head Office", is_head_office=True, is_active=True)
        pg = models.PrimaryGroup(id=1, name="Assets", code="ASSETS", nature="ASSET", issuing_office_id=1)
        grp = models.GroupInPrimary(id=1, primary_group_id=1, name="Loans & Advances", code="LOANS_ADV_ASSET", issuing_office_id=1)
        sub = models.SubgroupInGroup(id=1, group_id=1, name="Driver Trip Advances", code="ADV_DRIVER_TRIP", issuing_office_id=1)
        base_acc = models.Account(id=1, name="Cash", code="ACC_CASH", group_id=1, subgroup_id=1, issuing_office_id=1)
        driver = models.Driver(id=10, name="Ramesh Kumar", phone="9999999999", issuing_office_id=1, is_active=True)
        consigner = models.Consigner(id=1, name="CNG", code="CNG-1", issuing_office_id=1, is_active=True)
        consignee = models.Consignee(id=1, name="CNE", code="CNE-1", issuing_office_id=1, is_active=True)
        loc = models.Location(id=1, state="Delhi", city_name="New Delhi", issuing_office_id=1, is_active=True)
        job = models.Job(
            id=1, job_number="JOB-1", job_date=date(2026, 4, 1),
            consigner_id=1, consignee_id=1, origin_location_id=1, destination_location_id=1, issuing_office_id=1,
        )
        lr = models.LR(
            id=1, job_id=1, lr_number="LR-1", lr_date=date(2026, 4, 1),
            consigner_id=1, consignee_id=1, origin_location_id=1, destination_location_id=1,
            vehicle_source="OWNED", vehicle_number="MH01AB1001", driver_name="Ramesh Kumar", issuing_office_id=1,
        )
        hc = models.HireChallan(
            id=1, challan_number="HC-1", challan_date=date(2026, 4, 1),
            lr_id=1, driver_id=10, driver_name="Ramesh Kumar", vehicle_number="MH01AB1001", issuing_office_id=1,
        )
        session.add_all([branch, pg, grp, sub, base_acc, driver, consigner, consignee, loc, job, lr, hc])
        await session.commit()

    # 1. get_accounts should auto-provision driver's ledger account scoped to office 1 & serialize driver_id
    async with sm() as session:
        accs = await get_accounts(session, office_id=1)
        drv_accs = [AccountResponse.model_validate(a) for a in accs if a.driver_id == 10]
        assert len(drv_accs) == 1
        assert drv_accs[0].driver_id == 10
        assert drv_accs[0].issuing_office_id == 1
        assert "Ramesh Kumar" in drv_accs[0].name

    # Warm up query path
    async with sm() as session:
        await get_trip_context_by_lr(session, 1)

    # 2. Verify get_trip_context_by_lr and get_trip_context_by_hc(lite=True) have minimal queries & no cascades
    async with sm() as session:
        queries.clear()
        lr_ctx = await get_trip_context_by_lr(session, 1)
        assert len(lr_ctx.hire_challans) == 1
        assert lr_ctx.hire_challans[0].id == 1
        assert len(queries) <= 4
        joined_lr = "\n".join(queries)
        assert "transport_sim_trips" not in joined_lr
        assert "transport_fastag_trips" not in joined_lr

        queries.clear()
        hc_ctx = await get_trip_context_by_hc(session, 1, lite=True)
        assert hc_ctx.driver_id == 10
        assert hc_ctx.driver_account_id is not None
        assert hc_ctx.driver_account_name is not None
        assert hc_ctx.driver_ledger_balance == Decimal("0.00")
        joined_hc = "\n".join(queries)
        assert "transport_sim_trips" not in joined_hc
        assert "transport_fastag_trips" not in joined_hc
        assert "fleet_fastag_expenses" not in joined_hc
        assert "transport_pod_records" not in joined_hc

    await engine.dispose()


@pytest.mark.asyncio
async def test_otc_batch_diagnostics_and_driver_ledger_no_n_plus_1():
    """
    Verify list_own_truck_challans + compute_otc_closure_diagnostics_batch
    and get_driver_ledger_report run in O(1) constant queries regardless of OTC/Driver count.
    """
    from app.modules.fleet.service import get_driver_ledger_report
    from app.modules.transport.service import compute_otc_closure_diagnostics_batch, list_own_truck_challans

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(TenantBase.metadata.create_all)

    queries: list[str] = []

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def _track(conn, cursor, stmt, params, ctx, executemany):
        if stmt.lstrip().upper().startswith("SELECT"):
            queries.append(stmt.splitlines()[0][:120])

    sm = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with sm() as session:
        branch = models.Branch(id=1, code="HQ", name="Head Office", is_head_office=True, is_active=True)
        consigner = models.Consigner(id=1, name="CNG", code="CNG-1", issuing_office_id=1, is_active=True)
        consignee = models.Consignee(id=1, name="CNE", code="CNE-1", issuing_office_id=1, is_active=True)
        loc = models.Location(id=1, state="Delhi", city_name="New Delhi", issuing_office_id=1, is_active=True)
        client = models.BillingClient(id=1, name="Client One", issuing_office_id=1, is_active=True)
        cv = models.CompanyVehicle(id=1, vehicle_number="DL01XY9999", vehicle_type="32FT", issuing_office_id=1, is_active=True)
        session.add_all([branch, consigner, consignee, loc, client, cv])
        await session.flush()

        for i in range(1, 7):
            drv = models.Driver(id=i, name=f"Driver {i}", phone=f"999999000{i}", issuing_office_id=1, is_active=True)
            session.add(drv)
            await session.flush()
            lr = models.LR(
                id=i, lr_number=f"LR-OTC-{i}", lr_date=date(2026, 5, i),
                consigner_id=1, consignee_id=1, origin_location_id=1, destination_location_id=1,
                billing_customer_id=1, company_vehicle_id=1, driver_id=i,
                vehicle_source="COMPANY", vehicle_number="DL01XY9999",
                total_freight_amount=Decimal("25000.00"), issuing_office_id=1,
            )
            session.add(lr)
            await session.flush()
            otc = models.OwnTruckChallan(
                id=i, otc_number=f"OTC-2026-{i:04d}", otc_date=date(2026, 5, i),
                financial_year="2026-2027", issuing_office_id=1, lr_id=i,
                company_vehicle_id=1, vehicle_number="DL01XY9999", driver_id=i,
                driver_name=drv.name, status="ISSUED",
            )
            session.add(otc)
            await session.flush()
            session.add(models.TripAdvance(
                advance_number=f"ATD-{i:04d}", issuing_office_id=1, lr_id=i,
                own_truck_challan_id=i, company_vehicle_id=1, driver_id=i,
                vehicle_number="DL01XY9999", advance_amount=Decimal("4000.00"),
                settled_amount=Decimal("0.00"), balance_due=Decimal("4000.00"),
                advance_date=date(2026, 5, i), status="OPEN", is_void=False,
            ))
        await session.commit()

    async with sm() as session:
        queries.clear()
        otcs = await list_own_truck_challans(session, office_id=1)
        diags = await compute_otc_closure_diagnostics_batch(session, otcs)
        assert len(otcs) == 6
        assert len(diags) == 6
        assert all(diags[o.id]["total_advances"] == Decimal("4000.00") for o in otcs)
        # Constant query count (6 selectinload + 4 batch diagnostic queries <= 11 total for all 6 OTCs, NOT 4N+1)
        assert len(queries) <= 12
        assert "transport_sim_trips" not in "\n".join(queries)

        queries.clear()
        dl_rep = await get_driver_ledger_report(session, office_id=1, financial_year="2026-2027")
        assert dl_rep.total_drivers == 6
        assert dl_rep.total_advances_paid == Decimal("24000.00")
        assert len(queries) <= 6

    # 3. Verify batched statements, duties/taxes, and shared balance sheet/dashboard snapshots
    from app.modules.statements.service import get_os_debtor, get_os_creditor
    from app.modules.accounts.master_ledger_service import list_duties_and_taxes_ledgers
    from app.modules.reports.service import get_balance_sheet, get_account_dashboard

    async with sm() as session:
        queries.clear()
        os_dr = await get_os_debtor(session, as_of_date=date(2026, 5, 31), office_id=1)
        os_cr = await get_os_creditor(session, as_of_date=date(2026, 5, 31), office_id=1)
        assert os_dr.total_outstanding >= Decimal("0.00")
        assert os_cr.total_outstanding >= Decimal("0.00")
        assert len(queries) <= 8

        dt_list = await list_duties_and_taxes_ledgers(session, office_id=1)
        assert isinstance(dt_list, list)

        bs = await get_balance_sheet(session, as_of_date=date(2026, 5, 31), office_id=1)
        assert bs.is_balanced is True
        dash = await get_account_dashboard(session, months=2, office_id=1)
        assert dash.assets == bs.total_assets

    await engine.dispose()

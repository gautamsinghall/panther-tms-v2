import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.config import settings
from app.core.database import control_engine, close_all_connections, ControlSessionLocal
from app.core.errors import register_error_handlers
from app.control.models import ControlBase
from app.tenant_db.base import TenantBase
import app.tenant_db.models as models
from app.control.service import seed_plans_and_entitlements
from app.control.router import router as control_router
from app.auth.router import router as auth_router
from app.modules.general.router import router as general_router
from app.modules.settings.router import router as settings_router
from app.modules.transport.router import router as transport_router
from app.modules.transport_reports.router import router as transport_reports_router
from app.modules.misc.router import router as misc_router
from app.modules.accounts.router import router as accounts_router
from app.modules.einvoicing.router import router as einvoicing_router
from app.modules.reports.router import router as reports_router
from app.modules.statements.router import router as statements_router
from app.modules.fleet.router import router as fleet_router
from app.modules.home.router import router as home_router
from app.modules.profile.router import router as profile_router
from app.modules.ai.router import router as ai_router
from app.modules.internal_wa.router import router as internal_wa_router

logger = logging.getLogger(__name__)


async def normalize_tenant_locations_background() -> None:
    try:
        from sqlalchemy import select
        from app.control.models import Tenant
        from app.control.service import normalize_tenant_locations
        from app.core.database import get_tenant_session_maker
        async with ControlSessionLocal() as session:
            result = await session.execute(select(Tenant.db_name).where(Tenant.db_name.isnot(None)))
            db_names = result.scalars().all()
        for db_name in db_names:
            try:
                async with get_tenant_session_maker(db_name)() as session:
                    await normalize_tenant_locations(session)
            except Exception:
                logger.exception("Tenant location normalization failed for %s", db_name)
    except Exception as exc:
        logger.exception("Tenant location normalization task failed: %s", exc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    location_normalize_task = None
    # Startup: Ensure control-plane tables exist and plans are seeded
    try:
        async with control_engine.begin() as conn:
            from sqlalchemy import text
            ctrl_lock = await conn.execute(text("SELECT pg_try_advisory_xact_lock(91827364);"))
            if ctrl_lock.scalar():
                try:
                    await conn.run_sync(ControlBase.metadata.create_all)
                except Exception as ca_err:
                    if "pg_type_typname_nsp_index" not in str(ca_err) and "already exists" not in str(ca_err):
                        raise

        async with ControlSessionLocal() as session:
            await seed_plans_and_entitlements(session)

            # Check and auto-provision demo tenant if missing
            from sqlalchemy import select, text, or_
            from app.control.models import Tenant
            from app.control.schemas import TenantProvisionRequest
            from app.control.service import provision_tenant
            from app.core.database import get_tenant_engine

            stmt = select(Tenant).where(
                or_(
                    Tenant.company_code == "DEMOLOGISTICS",
                    Tenant.tenant_id == "demo123456",
                )
            )
            res = await session.execute(stmt)
            if not res.scalar_one_or_none():
                req = TenantProvisionRequest(
                    company_name=settings.DEMO_TENANT_NAME,
                    company_code="DEMOLOGISTICS",
                    tenant_id="demo123456",
                    admin_email=settings.DEMO_ADMIN_EMAIL,
                    admin_password=settings.DEMO_ADMIN_PASSWORD,
                    admin_full_name="Operations Manager",
                    plan_code="PRO",
                )
                await provision_tenant(req, session)

            # Ensure fresh tenant schemas have base tables and performance indexes
            res = await session.execute(select(Tenant.db_name).where(Tenant.db_name.isnot(None)))
            tenant_dbs = [db for db in res.scalars().all() if db]
            for t_db in tenant_dbs:
                try:
                    t_engine = get_tenant_engine(t_db)
                    async with t_engine.begin() as t_conn:
                        await t_conn.execute(text("SELECT pg_advisory_xact_lock(84729104);"))
                        try:
                            await t_conn.run_sync(TenantBase.metadata.create_all)
                        except Exception as ca_err:
                            if "pg_type_typname_nsp_index" not in str(ca_err) and "already exists" not in str(ca_err):
                                raise

                        lt_check = await t_conn.execute(text("SELECT COUNT(*) FROM general_load_types;"))
                        if (lt_check.scalar() or 0) == 0:
                            default_load_types = [
                                ("Full Truck Load (FTL)", "FTL", "Full vehicle dedicated exclusively to one consignment"),
                                ("Part Truck Load (PTL / LTL)", "PTL", "Partial truck capacity sharing transit corridor"),
                                ("Parcel / Sundry", "PARCEL", "Small package or loose parcel consignment"),
                                ("Containerized Cargo", "CONTAINER", "ISO Standard 20ft / 40ft maritime and domestic container"),
                                ("Over Dimensional Cargo (ODC)", "ODC", "Heavy machinery / extra width/length cargo exceeding normal trailer"),
                                ("Bulk Cargo", "BULK", "Raw material / uncontained aggregates or loose commodity"),
                            ]
                            for lt_name, lt_code, lt_desc in default_load_types:
                                await t_conn.execute(
                                    text("INSERT INTO general_load_types (name, code, description, is_active, created_at, updated_at) VALUES (:name, :code, :desc, TRUE, NOW(), NOW()) ON CONFLICT DO NOTHING;"),
                                    {"name": lt_name, "code": lt_code, "desc": lt_desc},
                                )

                        vt_check = await t_conn.execute(text("SELECT COUNT(*) FROM general_vehicle_types;"))
                        if (vt_check.scalar() or 0) == 0:
                            default_vehicle_types = [
                                ("32 FT MXL", "32FT-MXL", "32 Feet Multi-Axle Container"),
                                ("32 FT SXL", "32FT-SXL", "32 Feet Single-Axle Container"),
                                ("24 FT", "24FT", "24 Feet Closed / Container Truck"),
                                ("22 FT", "22FT", "22 Feet Container / Taurus Truck"),
                                ("20 FT", "20FT", "20 Feet Container / Open Body Truck"),
                                ("19 FT", "19FT", "19 Feet Eicher / LCV"),
                                ("17 FT", "17FT", "17 Feet Canter / LCV"),
                                ("14 FT Canter", "14FT", "14 Feet Light Commercial Vehicle"),
                                ("40 FT Trailer", "40FT", "40 Feet High / Low Bed Trailer"),
                                ("Tata Ace / Pickup", "PICKUP", "Small commercial pickup vehicle"),
                            ]
                            for vt_name, vt_code, vt_desc in default_vehicle_types:
                                await t_conn.execute(
                                    text("INSERT INTO general_vehicle_types (name, code, description, is_active, created_at, updated_at) VALUES (:name, :code, :desc, TRUE, NOW(), NOW()) ON CONFLICT DO NOTHING;"),
                                    {"name": vt_name, "code": vt_code, "desc": vt_desc},
                                )

                        await t_conn.execute(
                            text("UPDATE users SET is_active = true WHERE lower(email) = lower(:email);"),
                            {"email": settings.DEMO_ADMIN_EMAIL.lower().strip()},
                        )

                    async with t_engine.begin() as idx_conn:
                        await idx_conn.execute(text("SELECT pg_advisory_xact_lock(84729106);"))
                        # 1. Additive schema columns MUST run before CREATE INDEX statements referencing them
                        additive_cols = [
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS market_vehicle_id INTEGER REFERENCES transport_market_vehicles(id);",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS driver_id INTEGER REFERENCES transport_drivers(id);",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS lr_type VARCHAR(20) NOT NULL DEFAULT 'TRANSPORT';",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS space_sqft NUMERIC(12, 2);",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS is_closed BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS closed_at TIMESTAMPTZ;",
                            "ALTER TABLE transport_hire_challans ADD COLUMN IF NOT EXISTS voucher_id INTEGER REFERENCES accounts_vouchers(id);",
                            "ALTER TABLE transport_hire_challans ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS own_truck_challan_id INTEGER REFERENCES transport_own_truck_challans(id);",
                            "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
                            "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS is_void BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS own_truck_challan_id INTEGER REFERENCES transport_own_truck_challans(id);",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS driver_id INTEGER REFERENCES transport_drivers(id);",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS paid_by VARCHAR(30);",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS is_void BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS status VARCHAR(50) NOT NULL DEFAULT 'APPROVED';",
                            "ALTER TABLE fleet_fastag_expenses DROP COLUMN IF EXISTS hire_challan_id;",
                            "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS own_truck_challan_id INTEGER REFERENCES transport_own_truck_challans(id);",
                            "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
                            "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS driver_id INTEGER REFERENCES transport_drivers(id);",
                            "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS is_void BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE fleet_repair_services ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
                            "ALTER TABLE fleet_repair_services ADD COLUMN IF NOT EXISTS voucher_id INTEGER REFERENCES accounts_vouchers(id);",
                            "ALTER TABLE fleet_repair_services ADD COLUMN IF NOT EXISTS financial_year VARCHAR(20);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS job_type VARCHAR(20) NOT NULL DEFAULT 'TRANSPORT';",
                            "ALTER TABLE transport_jobs ALTER COLUMN consigner_id DROP NOT NULL;",
                            "ALTER TABLE transport_jobs ALTER COLUMN consignee_id DROP NOT NULL;",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS packing_pcs INTEGER;",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS expected_pallets INTEGER;",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS module_product VARCHAR(255);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS module_dimensions VARCHAR(120);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS pallet_dimensions VARCHAR(120);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS packing_location_id INTEGER REFERENCES general_locations(id);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS packing_address TEXT;",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS packing_contact_person VARCHAR(150);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS packing_mobile VARCHAR(30);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS pickup_location_id INTEGER REFERENCES general_locations(id);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS pickup_address TEXT;",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS pickup_contact_person VARCHAR(150);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS pickup_mobile VARCHAR(30);",
                            "ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS vehicle_type VARCHAR(100);",
                            "ALTER TABLE company_settings ADD COLUMN IF NOT EXISTS nature_transport BOOLEAN NOT NULL DEFAULT TRUE;",
                            "ALTER TABLE company_settings ADD COLUMN IF NOT EXISTS nature_packing BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE company_settings ADD COLUMN IF NOT EXISTS nature_warehouse BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE misc_charge_heads ADD COLUMN IF NOT EXISTS account_id INTEGER REFERENCES misc_accounts(id);",
                            "ALTER TABLE accounts_ledger_entries ADD COLUMN IF NOT EXISTS is_cleared BOOLEAN;",
                            "ALTER TABLE accounts_ledger_entries ADD COLUMN IF NOT EXISTS clearance_date DATE;",
                            "ALTER TABLE accounts_ledger_entries ADD COLUMN IF NOT EXISTS cleared_by_id INTEGER REFERENCES users(id);",
                            "ALTER TABLE accounts_ledger_entries ADD COLUMN IF NOT EXISTS cleared_at TIMESTAMPTZ;",
                            "ALTER TABLE general_vendors ADD COLUMN IF NOT EXISTS route_lanes JSON DEFAULT '[]'::json;",
                            "ALTER TABLE transport_vehicle_owners ADD COLUMN IF NOT EXISTS route_lanes JSON DEFAULT '[]'::json;",
                            "ALTER TABLE settings_series_masters ADD COLUMN IF NOT EXISTS include_month BOOLEAN NOT NULL DEFAULT FALSE;",
                            "ALTER TABLE settings_series_masters ADD COLUMN IF NOT EXISTS number_length INTEGER NOT NULL DEFAULT 4;",
                        ]
                        perf_indexes = [
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_lr_date ON transport_lrs (lr_date);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_job_id ON transport_lrs (job_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_consigner_id ON transport_lrs (consigner_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_consignee_id ON transport_lrs (consignee_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_billing_customer_id ON transport_lrs (billing_customer_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_office_created ON transport_lrs (issuing_office_id, created_at DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_challan_date ON transport_hire_challans (challan_date);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_lr_id ON transport_hire_challans (lr_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_vendor_id ON transport_hire_challans (vendor_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_driver_id ON transport_hire_challans (driver_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_office_created ON transport_hire_challans (issuing_office_id, created_at DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_ar_lr_id ON transport_arrival_reports (lr_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_ar_hc_id ON transport_arrival_reports (hire_challan_id);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_lr_id ON accounts_vouchers (lr_id);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_hc_id ON accounts_vouchers (hire_challan_id);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_office_type_void ON accounts_vouchers (issuing_office_id, voucher_type, is_void, id DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_te_expense_date ON fleet_trip_expenses (expense_date);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_te_office_void_date ON fleet_trip_expenses (issuing_office_id, is_void, expense_date DESC, id DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_ta_advance_date ON fleet_trip_advances (advance_date);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_ta_office_void_date ON fleet_trip_advances (issuing_office_id, is_void, advance_date DESC, id DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_company_vehicle_id ON transport_lrs (company_vehicle_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_driver_id ON transport_lrs (driver_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_fy ON transport_lrs (financial_year);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_office_status_date ON transport_lrs (issuing_office_id, status, lr_date DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_lrs_vehicle_status ON transport_lrs (vehicle_number, status);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_voucher_id ON transport_hire_challans (voucher_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_hc_fy ON transport_hire_challans (financial_year);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_otc_office_status_date ON transport_own_truck_challans (issuing_office_id, status, otc_date DESC);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_otc_lr_id ON transport_own_truck_challans (lr_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_otc_driver_id ON transport_own_truck_challans (driver_id);",
                            "CREATE INDEX IF NOT EXISTS ix_transport_jobs_job_type ON transport_jobs (job_type);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_otc_id ON accounts_vouchers (own_truck_challan_id);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_fy ON accounts_vouchers (financial_year);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_veh_type_void ON accounts_vouchers (company_vehicle_id, voucher_type, is_void);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_lr_type_void ON accounts_vouchers (lr_id, voucher_type, is_void);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_ledger_entries_acc_date ON accounts_ledger_entries (account_id, entry_date);",
                            "CREATE INDEX IF NOT EXISTS ix_accounts_ledger_entries_voucher_id ON accounts_ledger_entries (voucher_id);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_te_otc_id ON fleet_trip_expenses (own_truck_challan_id);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_te_driver_void_date ON fleet_trip_expenses (issuing_office_id, is_void, driver_id, expense_date);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_te_veh_void ON fleet_trip_expenses (vehicle_number, is_void, status);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_ta_otc_id ON fleet_trip_advances (own_truck_challan_id);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_ta_driver_void_date ON fleet_trip_advances (issuing_office_id, is_void, driver_id, advance_date);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_ds_office_void_driver ON fleet_driver_settlements (issuing_office_id, is_void, driver_id, settlement_date);",
                            "CREATE INDEX IF NOT EXISTS ix_fleet_rs_company_veh_fy ON fleet_repair_services (company_vehicle_id, financial_year);",
                            "CREATE INDEX IF NOT EXISTS ix_acc_ob_fy_office ON accounts_opening_balances (financial_year, issuing_office_id);",
                            "CREATE INDEX IF NOT EXISTS ix_acc_ob_audit_fy_dt ON accounts_opening_balance_audits (financial_year, created_at DESC);",
                        ]
                        for ddl_sql in additive_cols + perf_indexes:
                            try:
                                async with idx_conn.begin_nested():
                                    await idx_conn.execute(text(ddl_sql))
                            except Exception as ddl_err:
                                logger.warning("Tenant %s DDL skipped (%s): %s", t_db, ddl_sql[:60], ddl_err)
                except Exception as t_err:
                    logger.exception("Notice: Tenant %s setup: %s", t_db, t_err)

    except Exception as e:
        print(f"Startup initialization notice: {e}")

    location_normalize_task = asyncio.create_task(normalize_tenant_locations_background())
    yield

    # Shutdown: Close all database engines cleanly
    if location_normalize_task and not location_normalize_task.done():
        location_normalize_task.cancel()
        await asyncio.gather(location_normalize_task, return_exceptions=True)
    try:
        await close_all_connections()
    except Exception:
        pass


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
    description="Multi-tenant SaaS Transport Management System",
    lifespan=lifespan,
)

# Register error handlers for standardized API error envelopes
register_error_handlers(app)


# Cache-Control + All-Offices View-Only enforcement middleware
class CacheControlMiddleware(BaseHTTPMiddleware):
    # Endpoints that serve relatively stable data — 30s stale-while-revalidate
    CACHEABLE_PREFIXES = (
        "/api/v1/home/",
        "/api/v1/general/",
        "/api/v1/misc/",
        "/api/v1/transport/vehicle-owners",
        "/api/v1/transport/drivers",
        "/api/v1/transport/market-vehicles",
        "/api/v1/transport/company-vehicles",
    )
    # Short-lived data: list endpoints with frequent mutations
    SHORT_CACHE_PREFIXES = (
        "/api/v1/transport/jobs",
        "/api/v1/transport/lrs",
        "/api/v1/transport/hire-challans",
        "/api/v1/accounts/",
    )

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/api/v1/") and request.method in ("POST", "PUT", "PATCH", "DELETE"):
            path = request.url.path.rstrip("/")
            if not (path.startswith("/api/v1/auth") or path.startswith("/api/v1/control") or path == "/api/v1/ai/chat"):
                office_hdr = (request.headers.get("X-Office-ID") or "").strip().lower()
                office_qry = (
                    request.query_params.get("office_id")
                    or request.query_params.get("issuing_office_id")
                    or ""
                ).strip().lower()
                raw_office = office_qry or office_hdr
                if raw_office in ("all", "0", "consolidated"):
                    return JSONResponse(
                        status_code=403,
                        content={
                            "error_code": "FORBIDDEN",
                            "message": "All Issuing Offices is in View-Only Mode. Please select a specific issuing office to create, edit, or delete records.",
                            "details": None,
                        },
                    )

        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            # Invalidate tenant-scoped server cache on successful writes
            if request.method in ("POST", "PUT", "PATCH", "DELETE") and response.status_code < 400:
                t_db = getattr(request.state, "tenant_db_name", None)
                if t_db:
                    try:
                        from app.core.cache import bump_tenant_cache_version
                        await bump_tenant_cache_version(t_db)
                    except Exception:
                        pass
            # Strictly prevent cross-company browser/proxy cache leakage across office switches
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
            response.headers["Vary"] = "X-Office-ID, Authorization, X-Tenant-ID"
        return response


app.add_middleware(CacheControlMiddleware)

# Response compression (added BEFORE CORS so CORS wraps the outermost layer)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS configuration — use allow_origins=["*"] for broadest compatibility.
# NOTE: When allow_origins=["*"], allow_credentials must be False per spec.
# So we use allow_origin_regex to allow all origins WITH credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# Explicit preflight handler for any route — guarantees CORS headers on OPTIONS
@app.options("/{full_path:path}")
async def preflight_handler(request: Request, full_path: str):
    from fastapi.responses import Response
    origin = request.headers.get("origin", "*")
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": request.headers.get("access-control-request-headers", "*"),
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Max-Age": "86400",
        },
    )


# Base health & info
@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/", tags=["System"])
async def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": "0.1.0",
        "docs": "/docs",
    }


# Include API Routers
app.include_router(control_router)  # /control/plans, /control/signup, /control/webhooks
app.include_router(control_router, prefix=settings.API_V1_PREFIX)
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(general_router, prefix=settings.API_V1_PREFIX)
app.include_router(settings_router, prefix=settings.API_V1_PREFIX)
app.include_router(transport_router, prefix=settings.API_V1_PREFIX)
app.include_router(transport_reports_router, prefix=settings.API_V1_PREFIX)
app.include_router(misc_router, prefix=settings.API_V1_PREFIX)
app.include_router(accounts_router, prefix=settings.API_V1_PREFIX)
app.include_router(einvoicing_router, prefix=settings.API_V1_PREFIX)
app.include_router(reports_router, prefix=settings.API_V1_PREFIX)
app.include_router(statements_router, prefix=settings.API_V1_PREFIX)
app.include_router(fleet_router, prefix=settings.API_V1_PREFIX)
app.include_router(home_router, prefix=settings.API_V1_PREFIX)
app.include_router(profile_router, prefix=settings.API_V1_PREFIX)
app.include_router(ai_router, prefix=settings.API_V1_PREFIX)
app.include_router(internal_wa_router, prefix=settings.API_V1_PREFIX)
app.include_router(profile_router)
app.include_router(transport_router)

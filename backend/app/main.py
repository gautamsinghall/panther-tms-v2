import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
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
            has_ctrl_lock = ctrl_lock.scalar()
            if has_ctrl_lock:
                try:
                    await conn.run_sync(ControlBase.metadata.create_all)
                except Exception as ca_err:
                    if "pg_type_typname_nsp_index" not in str(ca_err) and "already exists" not in str(ca_err):
                        raise
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS tenant_id VARCHAR(10);"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS company_code VARCHAR(100);"))
                await conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_tenants_tenant_id ON tenants(tenant_id);"))
                await conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_tenants_company_code ON tenants(company_code);"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS subscription_id VARCHAR(100);"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS subscription_status VARCHAR(50) DEFAULT 'ACTIVE';"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS current_period_start TIMESTAMPTZ;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS current_period_end TIMESTAMPTZ;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS grace_period_until TIMESTAMPTZ;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS razorpay_customer_id VARCHAR(100);"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS gst_credits_left INTEGER DEFAULT 0;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS pan_credits_left INTEGER DEFAULT 0;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS rc_credits_left INTEGER DEFAULT 0;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS dl_credits_left INTEGER DEFAULT 0;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS fastag_credits_left INTEGER DEFAULT 0;"))
                await conn.execute(text("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS sim_wallet_balance NUMERIC(12, 2) DEFAULT 0.00;"))
                # Only initialize to 0 if NULL (new or uninitialized column); never overwrite existing/recharged credits on re-runs
                await conn.execute(text("UPDATE tenants SET gst_credits_left = 0 WHERE gst_credits_left IS NULL;"))
                await conn.execute(text("UPDATE tenants SET pan_credits_left = 0 WHERE pan_credits_left IS NULL;"))
                await conn.execute(text("UPDATE tenants SET rc_credits_left = 0 WHERE rc_credits_left IS NULL;"))
                await conn.execute(text("UPDATE tenants SET dl_credits_left = 0 WHERE dl_credits_left IS NULL;"))
                await conn.execute(text("UPDATE tenants SET fastag_credits_left = 0 WHERE fastag_credits_left IS NULL;"))
                await conn.execute(text("UPDATE tenants SET sim_wallet_balance = 0.00 WHERE sim_wallet_balance IS NULL;"))
                # Verification credits default to 0 for all tenants (recharged via panther_control)
                await conn.execute(text("UPDATE tenants SET rc_credits_left = 0 WHERE (tenant_id = 'demo123456' OR company_code = 'DEMOLOGISTICS') AND rc_credits_left = 100;"))
                await conn.execute(text("UPDATE tenants SET dl_credits_left = 0 WHERE (tenant_id = 'demo123456' OR company_code = 'DEMOLOGISTICS') AND dl_credits_left = 100;"))
                # fastag_wallet_transactions must NEVER be in panther_control; only in tenant DBs
                await conn.execute(text("DROP TABLE IF EXISTS fastag_wallet_transactions;"))
                await conn.execute(text("DROP TABLE IF EXISTS sim_wallet_transactions;"))
                await conn.execute(text("DROP TABLE IF EXISTS postal_locations;"))
                # Backfill existing records if any
                await conn.execute(text("UPDATE tenants SET tenant_id = 'demo123456' WHERE (tenant_id IS NULL OR tenant_id = '') AND (company_name ILIKE '%demo%');"))
                await conn.execute(text("UPDATE tenants SET company_code = 'DEMOLOGISTICS' WHERE (company_code IS NULL OR company_code = '') AND (company_name ILIKE '%demo%');"))
                await conn.execute(text("UPDATE tenants SET tenant_id = SUBSTRING(MD5(id::text || clock_timestamp()::text) FROM 1 FOR 10) WHERE tenant_id IS NULL OR tenant_id = '';"))
                await conn.execute(text("UPDATE tenants SET company_code = UPPER(REGEXP_REPLACE(company_name, '[^a-zA-Z]', '', 'g')) WHERE company_code IS NULL OR company_code = '';"))
                # Ensure db_name is panther_tenant_companycode
                await conn.execute(text("UPDATE tenants SET db_name = 'panther_tenant_' || LOWER(company_code) WHERE company_code IS NOT NULL AND company_code != '';"))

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

            # Ensure active tenant tables have required schema and columns
            res = await session.execute(select(Tenant.db_name).where(Tenant.db_name.isnot(None)))
            tenant_dbs = [db for db in res.scalars().all() if db]
            for t_db in tenant_dbs:
                try:
                    t_engine = get_tenant_engine(t_db)
                    async with t_engine.begin() as t_conn:
                        # Blocking xact lock ensures secondary workers wait for migration commit before serving traffic
                        await t_conn.execute(text("SELECT pg_advisory_xact_lock(84729104);"))

                        has_legacy_thn = (await t_conn.execute(text("SELECT to_regclass('public.transport_truck_hiring_notes');"))).scalar()
                        has_loading_slips = (await t_conn.execute(text("SELECT to_regclass('public.transport_loading_slips');"))).scalar()
                        if has_legacy_thn and not has_loading_slips:
                            await t_conn.execute(text("ALTER TABLE transport_truck_hiring_notes RENAME TO transport_loading_slips;"))

                        try:
                            await t_conn.run_sync(TenantBase.metadata.create_all)
                        except Exception as ca_err:
                            if "pg_type_typname_nsp_index" not in str(ca_err) and "already exists" not in str(ca_err):
                                raise

                        await t_conn.execute(text("ALTER TABLE general_billing_clients ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT 'India';"))
                        await t_conn.execute(text("ALTER TABLE general_billing_clients ADD COLUMN IF NOT EXISTS incorporation_date DATE;"))
                        await t_conn.execute(text("ALTER TABLE general_billing_clients ADD COLUMN IF NOT EXISTS billing_state VARCHAR(100);"))
                        await t_conn.execute(text("ALTER TABLE general_billing_clients ADD COLUMN IF NOT EXISTS group_company_id INTEGER REFERENCES general_group_companies(id) ON DELETE SET NULL;"))
                        for gc_col in ["smart_ledger_group", "legal_name", "cin", "gstin", "pan", "registered_address"]:
                            await t_conn.execute(text(f"ALTER TABLE general_group_companies DROP COLUMN IF EXISTS {gc_col};"))
                        await t_conn.execute(text("ALTER TABLE general_consignees ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT 'India';"))
                        await t_conn.execute(text("ALTER TABLE general_consignees ADD COLUMN IF NOT EXISTS location_id INTEGER REFERENCES general_locations(id);"))
                        await t_conn.execute(text("ALTER TABLE general_consigners ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT 'India';"))
                        await t_conn.execute(text("ALTER TABLE general_consigners ADD COLUMN IF NOT EXISTS location_id INTEGER REFERENCES general_locations(id);"))
                        await t_conn.execute(text("ALTER TABLE general_vendors ADD COLUMN IF NOT EXISTS country VARCHAR(100) DEFAULT 'India';"))
                        for v_col in [
                            "incorporation_date DATE",
                            "phone VARCHAR(50)",
                            "email VARCHAR(255)",
                            "pan VARCHAR(10)",
                            "pan_state VARCHAR(100)",
                            "tan_no VARCHAR(20)",
                            "gstin VARCHAR(15)",
                            "billing_state VARCHAR(100)",
                            "gst_exempt VARCHAR(50) DEFAULT 'No'",
                            "tds_declaration VARCHAR(100)",
                            "address_type VARCHAR(100)",
                            "address TEXT",
                            "state VARCHAR(100)",
                            "city VARCHAR(100)",
                            "pincode VARCHAR(20)",
                            "secondary_address_type VARCHAR(100)",
                            "secondary_address TEXT",
                            "secondary_country VARCHAR(100) DEFAULT 'India'",
                            "secondary_state VARCHAR(100)",
                            "secondary_city VARCHAR(100)",
                            "secondary_pincode VARCHAR(20)",
                            "fax VARCHAR(50)",
                            "website VARCHAR(255)",
                            "industry VARCHAR(100)",
                            "legal_status VARCHAR(100)",
                            "group_company VARCHAR(150)",
                            "account_status VARCHAR(50) DEFAULT 'Active'",
                            "is_active BOOLEAN DEFAULT TRUE",
                            "issuing_office_id INTEGER REFERENCES profile_branches(id)",
                            "created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP",
                            "updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE general_vendors ADD COLUMN IF NOT EXISTS {v_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_jobs ADD COLUMN IF NOT EXISTS billing_client_id INTEGER REFERENCES general_billing_clients(id);"))
                        await t_conn.execute(text("ALTER TABLE transport_jobs ALTER COLUMN estimated_weight_mt DROP NOT NULL;"))
                        await t_conn.execute(text("ALTER TABLE transport_jobs ALTER COLUMN estimated_packages DROP NOT NULL;"))
                        await t_conn.execute(text("ALTER TABLE transport_drivers ALTER COLUMN license_number DROP NOT NULL;"))
                        for drv_col in [
                            "dl_status VARCHAR(50)",
                            "vehicle_classes VARCHAR(255)",
                            "valid_from DATE",
                            "valid_upto DATE",
                            "aadhar_no VARCHAR(50)",
                            "pan_no VARCHAR(50)",
                            "license_doc TEXT",
                            "aadhar_doc TEXT",
                            "pan_doc TEXT",
                            "dob DATE",
                            "is_verified BOOLEAN DEFAULT FALSE",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_drivers ADD COLUMN IF NOT EXISTS {drv_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_company_vehicles ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;"))
                        await t_conn.execute(text("ALTER TABLE transport_market_vehicles ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;"))
                        for cs_col in [
                            "city VARCHAR(100)", "state VARCHAR(100)", "pincode VARCHAR(20)", "phone VARCHAR(50)", "email VARCHAR(255)",
                            "bank_name VARCHAR(150)", "bank_account_no VARCHAR(50)", "bank_ifsc VARCHAR(20)", "bank_branch VARCHAR(150)",
                            "website VARCHAR(255)", "logo_url TEXT", "signature_url TEXT",
                            "signing_authority_name VARCHAR(255)", "signing_authority_designation VARCHAR(255)",
                            "issuing_office VARCHAR(255)", "default_issuing_office_id INTEGER",
                            "ewb_username VARCHAR(100)", "ewb_password VARCHAR(255)", "ewb_gstin VARCHAR(20)",
                            "is_ewb_active BOOLEAN DEFAULT TRUE",
                            "is_gst_active BOOLEAN DEFAULT TRUE", "is_pan_active BOOLEAN DEFAULT TRUE",
                            "is_rc_active BOOLEAN DEFAULT TRUE", "is_dl_active BOOLEAN DEFAULT TRUE",
                            "gsp_client_id_override VARCHAR(255)", "gsp_client_secret_override VARCHAR(255)", "gsp_base_url_override VARCHAR(255)",
                            "rc_api_key_override VARCHAR(255)", "dl_api_key_override VARCHAR(255)",
                            "rc_api_url_override VARCHAR(255)", "dl_api_url_override VARCHAR(255)",
                            "ft_base_url VARCHAR(255) DEFAULT 'https://api.freighttiger.com/api/tether'",
                            "ft_auth_token TEXT", "is_ft_active BOOLEAN DEFAULT TRUE",
                            "wheelseye_api_token VARCHAR(255)",
                            "wheelseye_base_url VARCHAR(255) DEFAULT 'https://api.wheelseye.com'",
                            "is_wheelseye_active BOOLEAN DEFAULT TRUE",
                            "fastag_cooldown_minutes INTEGER DEFAULT 10"
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE company_settings ADD COLUMN IF NOT EXISTS {cs_col};"))
                        await t_conn.execute(text("ALTER TABLE company_settings ALTER COLUMN logo_url TYPE TEXT;"))
                        await t_conn.execute(text("UPDATE company_settings SET ft_base_url = 'https://api.freighttiger.com/api/tether' WHERE ft_base_url LIKE '%integration.freighttiger.com%' OR ft_base_url IS NULL;"))

                        # Hire Challan & Arrival Report Revamp Schema Evolution
                        await t_conn.execute(text("ALTER TABLE transport_hire_challans ADD COLUMN IF NOT EXISTS created_by_user_id INTEGER;"))
                        await t_conn.execute(text("ALTER TABLE transport_hire_challans ADD COLUMN IF NOT EXISTS created_by_user_name VARCHAR(255);"))

                        for ar_col in [
                            "series_id INTEGER REFERENCES settings_series_masters(id)",
                            "delivered_date DATE DEFAULT CURRENT_DATE",
                            "hire_challan_id INTEGER REFERENCES transport_hire_challans(id)",
                            "issuing_office_id INTEGER REFERENCES profile_branches(id)",
                            "created_by_user_id INTEGER",
                            "customer_name VARCHAR(255)",
                            "from_location VARCHAR(150)",
                            "to_location VARCHAR(150)",
                            "lr_date DATE",
                            "transit_days INTEGER DEFAULT 0",
                            "eta VARCHAR(100)",
                            "booked_packages INTEGER DEFAULT 0",
                            "booked_weight NUMERIC(12, 3) DEFAULT 0.000",
                            "issued_by VARCHAR(150)",
                            "vehicle_number VARCHAR(20)",
                            "delivered_packages INTEGER DEFAULT 0",
                            "delivered_weight NUMERIC(12, 3) DEFAULT 0.000",
                            "shortage_packages INTEGER DEFAULT 0",
                            "shortage_weight NUMERIC(12, 3) DEFAULT 0.000",
                            "damage_packages INTEGER DEFAULT 0",
                            "damage_remarks TEXT",
                            "deduction_shortage NUMERIC(12, 2) DEFAULT 0.00",
                            "deduction_others NUMERIC(12, 2) DEFAULT 0.00",
                            "deduction_damage NUMERIC(12, 2) DEFAULT 0.00",
                            "deduction_delay NUMERIC(12, 2) DEFAULT 0.00",
                            "total_deductions NUMERIC(12, 2) DEFAULT 0.00",
                            "payable_detention NUMERIC(12, 2) DEFAULT 0.00",
                            "payable_mis_others NUMERIC(12, 2) DEFAULT 0.00",
                            "payable_labour NUMERIC(12, 2) DEFAULT 0.00",
                            "payable_border_expense NUMERIC(12, 2) DEFAULT 0.00",
                            "total_additional_payable NUMERIC(12, 2) DEFAULT 0.00",
                            "net_amount NUMERIC(12, 2) DEFAULT 0.00",
                            "vendor_id INTEGER REFERENCES general_vendors(id)",
                            "vendor_name VARCHAR(255)",
                            "delivered_time VARCHAR(20)",
                            "goods_condition VARCHAR(50) DEFAULT 'CORRECT'",
                            "debit_note_voucher_id INTEGER REFERENCES accounts_vouchers(id)",
                            "credit_note_voucher_id INTEGER REFERENCES accounts_vouchers(id)",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS {ar_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_arrival_reports ALTER COLUMN vehicle_number TYPE VARCHAR(30);"))
                        for col_drop_nn in ["packages_received", "packages_damaged", "packages_short"]:
                            try:
                                await t_conn.execute(text(f"ALTER TABLE transport_arrival_reports ALTER COLUMN {col_drop_nn} DROP NOT NULL;"))
                            except Exception:
                                pass

                        # Freight Tiger SIM Tracking Schema Evolution
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS transport_sim_trips (
                                id SERIAL PRIMARY KEY,
                                feed_unique_id VARCHAR(100) UNIQUE NOT NULL,
                                ft_trip_id BIGINT,
                                lr_id INTEGER REFERENCES transport_lrs(id),
                                vehicle_number VARCHAR(20) NOT NULL,
                                driver_name VARCHAR(150),
                                driver_phone VARCHAR(20) NOT NULL,
                                consent_status VARCHAR(50) DEFAULT 'PENDING' NOT NULL,
                                is_consent_done BOOLEAN DEFAULT FALSE NOT NULL,
                                status VARCHAR(50) DEFAULT 'Open' NOT NULL,
                                status_code INTEGER DEFAULT 1 NOT NULL,
                                share_url TEXT,
                                last_latitude NUMERIC(9, 6),
                                last_longitude NUMERIC(9, 6),
                                last_location_address TEXT,
                                recorded_at TIMESTAMP WITH TIME ZONE,
                                eta TIMESTAMP WITH TIME ZONE,
                                eta_updated_at TIMESTAMP WITH TIME ZONE,
                                distance_remaining_km NUMERIC(10, 2),
                                total_distance_km NUMERIC(10, 2),
                                origin_address TEXT,
                                destination_address TEXT,
                                route_code VARCHAR(100),
                                last_synced_at TIMESTAMP WITH TIME ZONE,
                                closed_at TIMESTAMP WITH TIME ZONE,
                                close_comment TEXT,
                                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
                                updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_sim_trips_feed_unique_id ON transport_sim_trips (feed_unique_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_sim_trips_vehicle_number ON transport_sim_trips (vehicle_number);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_sim_trips_driver_phone ON transport_sim_trips (driver_phone);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_sim_trips_lr_id ON transport_sim_trips (lr_id);"))
                        for sim_col in [
                            "operator_name VARCHAR(50)",
                            "consignor_name VARCHAR(200)",
                            "consignee_name VARCHAR(200)",
                            "milestone VARCHAR(100) DEFAULT 'In Transit'",
                            "trip_direction VARCHAR(50) DEFAULT 'Outbound'",
                            "is_delayed BOOLEAN DEFAULT FALSE",
                            "is_starred BOOLEAN DEFAULT FALSE",
                            "ewb_number VARCHAR(100)",
                            "ewb_expiry TIMESTAMP WITH TIME ZONE",
                            "comments JSON DEFAULT '[]'",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_sim_trips ADD COLUMN IF NOT EXISTS {sim_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_pod_records ALTER COLUMN document_path TYPE TEXT;"))
                        for br_col in [
                            "pan VARCHAR(10)", "bank_name VARCHAR(150)", "bank_account_no VARCHAR(50)",
                            "bank_ifsc VARCHAR(20)", "bank_branch VARCHAR(150)", "document_notes TEXT"
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE profile_branches ADD COLUMN IF NOT EXISTS {br_col};"))
                        await t_conn.execute(text("ALTER TABLE settings_series_masters ADD COLUMN IF NOT EXISTS series_mode VARCHAR(20) DEFAULT 'AUTOMATIC';"))
                        await t_conn.execute(text("ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS company_bank_account_id INTEGER REFERENCES company_bank_accounts(id);"))
                        await t_conn.execute(text("ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS company_bank_account_id INTEGER REFERENCES company_bank_accounts(id);"))
                        await t_conn.execute(text("ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_company_vehicle_id ON misc_accounts (company_vehicle_id);"))
                        await t_conn.execute(text("ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS fastag_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_fastag_vehicle_id ON misc_accounts (fastag_vehicle_id);"))
                        await t_conn.execute(text("ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS ledger_type VARCHAR(80);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_ledger_type ON misc_accounts (ledger_type);"))
                        await t_conn.execute(text("ALTER TABLE transport_company_vehicles ADD COLUMN IF NOT EXISTS account_id INTEGER REFERENCES misc_accounts(id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_company_vehicles_account_id ON transport_company_vehicles (account_id);"))
                        await t_conn.execute(text("ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_company_vehicle_id ON accounts_vouchers (company_vehicle_id);"))

                        # Tax API Transactions / Counter Schema Evolution (GST & PAN)
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS tax_api_transactions (
                                id SERIAL PRIMARY KEY,
                                api_type VARCHAR(10) NOT NULL,
                                query_value VARCHAR(50) NOT NULL,
                                state_code VARCHAR(10),
                                trade_name VARCHAR(255),
                                legal_name VARCHAR(255),
                                status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',
                                source VARCHAR(50) DEFAULT 'API_CENTER',
                                description VARCHAR(255),
                                credits_deducted INTEGER DEFAULT 1,
                                balance_after INTEGER,
                                counter_after INTEGER NOT NULL DEFAULT 1,
                                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
                            );
                        """))
                        await t_conn.execute(text("ALTER TABLE tax_api_transactions ADD COLUMN IF NOT EXISTS credits_deducted INTEGER DEFAULT 1;"))
                        await t_conn.execute(text("ALTER TABLE tax_api_transactions ADD COLUMN IF NOT EXISTS balance_after INTEGER;"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_tax_api_transactions_api_type ON tax_api_transactions (api_type);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_tax_api_transactions_query_value ON tax_api_transactions (query_value);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_tax_api_transactions_created_at ON tax_api_transactions (created_at);"))

                        # User Activity (Audit Log) Schema Evolution
                        for act_col in [
                            "user_name VARCHAR(255)",
                            "office_id INTEGER REFERENCES profile_branches(id) ON DELETE SET NULL",
                            "office_name VARCHAR(255)",
                            "office_code VARCHAR(50)",
                            "entity_identifier VARCHAR(255)",
                            "status VARCHAR(50) DEFAULT 'SUCCESS'",
                            "details_json JSON",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE settings_user_activities ADD COLUMN IF NOT EXISTS {act_col};"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_settings_user_activities_office_id ON settings_user_activities (office_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_settings_user_activities_entity_identifier ON settings_user_activities (entity_identifier);"))

                        # FASTag Wallet Transactions Table (Isolated in Tenant DB)
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS fastag_wallet_transactions (
                                id SERIAL PRIMARY KEY,
                                transaction_type VARCHAR(20) NOT NULL,
                                api_calls_count INTEGER NOT NULL DEFAULT 1,
                                rate_per_call NUMERIC(10, 2) NOT NULL DEFAULT 1.50,
                                amount NUMERIC(10, 2) NOT NULL DEFAULT 1.50,
                                vehicle_number VARCHAR(30),
                                description VARCHAR(255) NOT NULL,
                                balance_after INTEGER NOT NULL,
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_fastag_wallet_tx_created_at ON fastag_wallet_transactions(created_at);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_fastag_wallet_tx_vehicle ON fastag_wallet_transactions(vehicle_number);"))

                        # SIM Tracking Schema Evolution & Wallet Transactions (Isolated in Tenant DB)
                        await t_conn.execute(text("ALTER TABLE transport_sim_trips ADD COLUMN IF NOT EXISTS last_billed_at TIMESTAMPTZ;"))
                        await t_conn.execute(text("ALTER TABLE transport_sim_trips ADD COLUMN IF NOT EXISTS billing_cycles_charged INTEGER DEFAULT 1;"))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS sim_wallet_transactions (
                                id SERIAL PRIMARY KEY,
                                transaction_type VARCHAR(20) NOT NULL,
                                amount NUMERIC(10, 2) NOT NULL,
                                rate_per_day NUMERIC(10, 2) DEFAULT 8.50 NOT NULL,
                                days_billed INTEGER DEFAULT 1 NOT NULL,
                                vehicle_number VARCHAR(30),
                                trip_id VARCHAR(100),
                                description VARCHAR(255) NOT NULL,
                                balance_after NUMERIC(10, 2) NOT NULL,
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_sim_wallet_tx_created_at ON sim_wallet_transactions(created_at);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_sim_wallet_tx_vehicle ON sim_wallet_transactions(vehicle_number);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_sim_wallet_tx_trip_id ON sim_wallet_transactions(trip_id);"))
                        
                        # Email Gateway & Staff Notification Schema Evolution
                        await t_conn.execute(text("ALTER TABLE profile_email_settings ADD COLUMN IF NOT EXISTS use_ssl BOOLEAN DEFAULT FALSE;"))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS staff_email_recipients (
                                id SERIAL PRIMARY KEY,
                                name VARCHAR(150) NOT NULL,
                                email VARCHAR(255) NOT NULL,
                                department VARCHAR(100),
                                designation VARCHAR(100),
                                notification_types VARCHAR(500) NOT NULL DEFAULT 'lr_booking,invoicing,pod_delivery',
                                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_staff_email_recipients_email ON staff_email_recipients(email);"))

                        # Issuing Office Schema Evolution & Backfill
                        for office_col_tbl in [
                            "transport_lrs", "transport_jobs", "transport_hire_challans",
                            "accounts_vouchers", "settings_series_masters",
                            "general_billing_clients", "general_consignees", "general_consigners", "general_locations", "general_vendors"
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE {office_col_tbl} ADD COLUMN IF NOT EXISTS issuing_office_id INTEGER REFERENCES profile_branches(id);"))
                            await t_conn.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{office_col_tbl}_issuing_office_id ON {office_col_tbl} (issuing_office_id);"))

                        # 36-Field Standard LR Schema Evolution
                        for lr_col in [
                            "booking_status VARCHAR(50) DEFAULT 'Booked'",
                            "dispatch_date DATE DEFAULT CURRENT_DATE",
                            "appointment_date DATE",
                            "billing_customer_id INTEGER REFERENCES general_billing_clients(id)",
                            "via VARCHAR(255)",
                            "vehicle_type VARCHAR(100)",
                            "eway_bill_date DATE",
                            "eway_bill_expiry DATE",
                            "invoice_no VARCHAR(100)",
                            "invoice_date DATE",
                            "invoice_value NUMERIC(14, 2) DEFAULT 0.00",
                            "cha_job_number VARCHAR(100)",
                            "bill_of_entry VARCHAR(100)",
                            "container_no VARCHAR(100)",
                            "seal_no VARCHAR(100)",
                            "load_type_id INTEGER REFERENCES general_load_types(id)",
                            "load_type VARCHAR(100)",
                            "payment_type VARCHAR(50) DEFAULT 'To Be Billed'",
                            "show_amounts_in_print BOOLEAN DEFAULT FALSE",
                            "eta VARCHAR(100)",
                            "particulars TEXT",
                            "lr_series_id INTEGER REFERENCES settings_series_masters(id)",
                            "invoice_items JSONB DEFAULT '[]'::jsonb",
                            "shipment_status VARCHAR(50) DEFAULT 'Pending'",
                            "shipment_status_history JSONB DEFAULT '[]'::jsonb",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS {lr_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_lrs DROP COLUMN IF EXISTS payment_terms;"))
                        await t_conn.execute(text("ALTER TABLE transport_lrs ALTER COLUMN consigner_id DROP NOT NULL;"))
                        await t_conn.execute(text("ALTER TABLE transport_lrs ALTER COLUMN consignee_id DROP NOT NULL;"))
                        await t_conn.execute(text("ALTER TABLE transport_lrs ALTER COLUMN vehicle_number DROP NOT NULL;"))

                        # Hire Challan Standard Fields Evolution
                        for hc_col in [
                            "hc_series_id INTEGER REFERENCES settings_series_masters(id)",
                            "vendor_id INTEGER REFERENCES general_vendors(id)",
                            "vendor_ref_no VARCHAR(100)",
                            "tds_category VARCHAR(100)",
                            "loading_expenses JSONB DEFAULT '[]'::jsonb",
                            "unloading_expenses JSONB DEFAULT '[]'::jsonb",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_hire_challans ADD COLUMN IF NOT EXISTS {hc_col};"))

                        # Loading Slip (formerly Truck Hiring Note) Schema Evolution & Automatic Series
                        for old_col, new_col in [
                            ("note_number", "slip_number"),
                            ("note_date", "slip_date"),
                            ("agreed_rate", "total_freight"),
                            ("advance_cash", "advance_amount"),
                            ("balance_payable", "total_amount"),
                            ("terms_and_conditions", "remark"),
                        ]:
                            await t_conn.execute(text(f"""
                                DO $$
                                BEGIN
                                    IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='transport_loading_slips' AND column_name='{old_col}')
                                       AND NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='transport_loading_slips' AND column_name='{new_col}') THEN
                                        ALTER TABLE transport_loading_slips RENAME COLUMN {old_col} TO {new_col};
                                    END IF;
                                END $$;
                            """))
                        await t_conn.execute(text("""
                            DO $$
                            BEGIN
                                IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='transport_loading_slips' AND column_name='advance_diesel_slip') THEN
                                    ALTER TABLE transport_loading_slips ALTER COLUMN advance_diesel_slip DROP NOT NULL;
                                    ALTER TABLE transport_loading_slips ALTER COLUMN advance_diesel_slip SET DEFAULT 0.00;
                                END IF;
                            END $$;
                        """))
                        for ls_col in [
                            "slip_series_id INTEGER REFERENCES settings_series_masters(id)",
                            "issuing_office_id INTEGER REFERENCES profile_branches(id)",
                            "consigner_id INTEGER REFERENCES general_consigners(id)",
                            "consigner_name VARCHAR(255)",
                            "phone VARCHAR(50) DEFAULT '' NOT NULL",
                            "email VARCHAR(255)",
                            "pan VARCHAR(20)",
                            "lorry_coordinator VARCHAR(150)",
                            "lorry_coordinator_phone VARCHAR(50)",
                            "origin_location_id INTEGER REFERENCES general_locations(id)",
                            "destination_location_id INTEGER REFERENCES general_locations(id)",
                            "loading_point VARCHAR(150)",
                            "unloading_point VARCHAR(150)",
                            "lr_id INTEGER REFERENCES transport_lrs(id)",
                            "loading_date DATE",
                            "remark TEXT",
                            "total_freight NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "advance_amount NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "advance_diesel_slip NUMERIC(12, 2) DEFAULT 0.00",
                            "detention_charge NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "commission_amount NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "mamul_hammali NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "total_amount NUMERIC(12, 2) DEFAULT 0.00 NOT NULL",
                            "hire_challan_id INTEGER REFERENCES transport_hire_challans(id)",
                            "created_by_user_id INTEGER",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_loading_slips ADD COLUMN IF NOT EXISTS {ls_col};"))
                        await t_conn.execute(text("ALTER TABLE transport_loading_slips ALTER COLUMN vehicle_number TYPE VARCHAR(30);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_loading_slips_slip_number ON transport_loading_slips (slip_number);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_loading_slips_issuing_office_id ON transport_loading_slips (issuing_office_id);"))
                        await t_conn.execute(text("UPDATE role_permissions SET feature = 'loading_slip' WHERE module = 'transport' AND feature = 'truck_hiring_note';"))

                        has_any_ls_series = (await t_conn.execute(text("SELECT 1 FROM settings_series_masters WHERE document_type = 'LOADING_SLIP' LIMIT 1;"))).scalar()
                        if not has_any_ls_series:
                            cat_id_res = (await t_conn.execute(text("SELECT id FROM settings_series_categories WHERE code = 'TRANSPORT' LIMIT 1;"))).scalar()
                            if not cat_id_res:
                                await t_conn.execute(text("INSERT INTO settings_series_categories (name, code, description, is_active, created_at, updated_at) VALUES ('Transport Documents', 'TRANSPORT', 'LR, Hire Challan, Loading Slip, POD, Dispatch', TRUE, NOW(), NOW()) ON CONFLICT (code) DO NOTHING;"))
                                cat_id_res = (await t_conn.execute(text("SELECT id FROM settings_series_categories WHERE code = 'TRANSPORT' LIMIT 1;"))).scalar()
                            branches_rows = (await t_conn.execute(text("SELECT id, code FROM profile_branches WHERE is_active = TRUE ORDER BY is_head_office DESC, id ASC;"))).fetchall()
                            if branches_rows:
                                for br_id, br_code in branches_rows:
                                    b_code = (br_code or f"OFF{br_id}").upper().strip()
                                    await t_conn.execute(
                                        text("""
                                            INSERT INTO settings_series_masters
                                            (category_id, issuing_office_id, document_type, series_name, prefix, suffix, starting_number, current_number, financial_year, series_mode, is_default, is_active, created_at, updated_at)
                                            VALUES (:cat_id, :off_id, 'LOADING_SLIP', :sname, :pref, '', 1, 0, '2026-2027', 'AUTOMATIC', TRUE, TRUE, NOW(), NOW());
                                        """),
                                        {"cat_id": cat_id_res, "off_id": br_id, "sname": f"{b_code} LS", "pref": f"{b_code}-LS-"},
                                    )
                            else:
                                await t_conn.execute(
                                    text("""
                                        INSERT INTO settings_series_masters
                                        (category_id, issuing_office_id, document_type, series_name, prefix, suffix, starting_number, current_number, financial_year, series_mode, is_default, is_active, created_at, updated_at)
                                        VALUES (:cat_id, NULL, 'LOADING_SLIP', 'Standard Loading Slip Series', 'LS-', '', 1, 0, '2026-2027', 'AUTOMATIC', TRUE, TRUE, NOW(), NOW());
                                    """),
                                    {"cat_id": cat_id_res},
                                )

                        has_any_ar_series = (await t_conn.execute(text("SELECT 1 FROM settings_series_masters WHERE document_type = 'ARRIVAL_REPORT' LIMIT 1;"))).scalar()
                        if not has_any_ar_series:
                            cat_id_res = (await t_conn.execute(text("SELECT id FROM settings_series_categories WHERE code = 'TRANSPORT' LIMIT 1;"))).scalar()
                            if not cat_id_res:
                                await t_conn.execute(text("INSERT INTO settings_series_categories (name, code, description, is_active, created_at, updated_at) VALUES ('Transport Documents', 'TRANSPORT', 'LR, Hire Challan, Loading Slip, POD, Dispatch', TRUE, NOW(), NOW()) ON CONFLICT (code) DO NOTHING;"))
                                cat_id_res = (await t_conn.execute(text("SELECT id FROM settings_series_categories WHERE code = 'TRANSPORT' LIMIT 1;"))).scalar()
                            branches_rows = (await t_conn.execute(text("SELECT id, code FROM profile_branches WHERE is_active = TRUE ORDER BY is_head_office DESC, id ASC;"))).fetchall()
                            if branches_rows:
                                for br_id, br_code in branches_rows:
                                    b_code = (br_code or f"OFF{br_id}").upper().strip()
                                    await t_conn.execute(
                                        text("""
                                            INSERT INTO settings_series_masters
                                            (category_id, issuing_office_id, document_type, series_name, prefix, suffix, starting_number, current_number, financial_year, series_mode, is_default, is_active, created_at, updated_at)
                                            VALUES (:cat_id, :off_id, 'ARRIVAL_REPORT', :sname, :pref, '', 1, 0, '2026-2027', 'AUTOMATIC', TRUE, TRUE, NOW(), NOW());
                                        """),
                                        {"cat_id": cat_id_res, "off_id": br_id, "sname": f"{b_code} AR", "pref": f"{b_code}-AR-"},
                                    )
                            else:
                                await t_conn.execute(
                                    text("""
                                        INSERT INTO settings_series_masters
                                        (category_id, issuing_office_id, document_type, series_name, prefix, suffix, starting_number, current_number, financial_year, series_mode, is_default, is_active, created_at, updated_at)
                                        VALUES (:cat_id, NULL, 'ARRIVAL_REPORT', 'Standard Arrival Report Series', 'AR-', '', 1, 0, '2026-2027', 'AUTOMATIC', TRUE, TRUE, NOW(), NOW());
                                    """),
                                    {"cat_id": cat_id_res},
                                )

                        # Market Vehicle Extended 4-Step Fields Evolution
                        for mv_col in [
                            "ownership_type VARCHAR(50) DEFAULT 'Market Vehicle'",
                            "vehicle_description VARCHAR(255)",
                            "registration_date DATE",
                            "vehicle_class VARCHAR(100)",
                            "engine_number VARCHAR(100)",
                            "chassis_number VARCHAR(100)",
                            "financier VARCHAR(150)",
                            "gvw_kg NUMERIC(10, 2)",
                            "unladen_weight_kg NUMERIC(10, 2)",
                            "emission_norms VARCHAR(50)",
                            "color VARCHAR(50)",
                            "cylinders INTEGER",
                            "seating_capacity INTEGER",
                            "rc_status VARCHAR(50) DEFAULT 'ACTIVE'",
                            "tax_validity DATE",
                            "permit_validity DATE",
                            "has_jack BOOLEAN DEFAULT FALSE",
                            "has_raad BOOLEAN DEFAULT FALSE",
                            "has_pana BOOLEAN DEFAULT FALSE",
                            "has_stepney BOOLEAN DEFAULT FALSE",
                            "has_tarpaulin_rassi BOOLEAN DEFAULT FALSE",
                            "last_service_km INTEGER",
                            "last_service_done_at VARCHAR(150)",
                            "last_service_status VARCHAR(50)",
                            "driver_at_last_service VARCHAR(150)",
                            "driver_phone_at_last_service VARCHAR(20)",
                            "tyre_numbers VARCHAR(100)",
                            "rc_original_status VARCHAR(100)",
                            "rc_copy_doc TEXT",
                            "last_repair_bill_doc TEXT",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_market_vehicles ADD COLUMN IF NOT EXISTS {mv_col};"))

                        # Company Vehicle Extended 4-Step Fields Evolution
                        for cv_col in [
                            "owner_id INTEGER REFERENCES transport_vehicle_owners(id)",
                            "owner_name VARCHAR(150)",
                            "owner_phone VARCHAR(20)",
                            "puc_expiry DATE",
                            "ownership_type VARCHAR(50) DEFAULT 'Company Vehicle'",
                            "vehicle_description VARCHAR(255)",
                            "vehicle_class VARCHAR(100)",
                            "financier VARCHAR(150)",
                            "gvw_kg NUMERIC(10, 2)",
                            "unladen_weight_kg NUMERIC(10, 2)",
                            "emission_norms VARCHAR(50)",
                            "color VARCHAR(50)",
                            "cylinders INTEGER",
                            "seating_capacity INTEGER",
                            "rc_status VARCHAR(50) DEFAULT 'ACTIVE'",
                            "tax_validity DATE",
                            "permit_validity DATE",
                            "has_jack BOOLEAN DEFAULT FALSE",
                            "has_raad BOOLEAN DEFAULT FALSE",
                            "has_pana BOOLEAN DEFAULT FALSE",
                            "has_stepney BOOLEAN DEFAULT FALSE",
                            "has_tarpaulin_rassi BOOLEAN DEFAULT FALSE",
                            "last_service_km INTEGER",
                            "last_service_done_at VARCHAR(150)",
                            "last_service_status VARCHAR(50)",
                            "driver_at_last_service VARCHAR(150)",
                            "driver_phone_at_last_service VARCHAR(20)",
                            "tyre_numbers VARCHAR(100)",
                            "rc_original_status VARCHAR(100)",
                            "rc_copy_doc TEXT",
                            "last_repair_bill_doc TEXT",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE transport_company_vehicles ADD COLUMN IF NOT EXISTS {cv_col};"))

                        # Master Ledger, Accounts Party Reference & Voucher Schema Evolution
                        for acc_col in [
                            "billing_client_id INTEGER REFERENCES general_billing_clients(id)",
                            "vendor_id INTEGER REFERENCES general_vendors(id)",
                            "driver_id INTEGER REFERENCES transport_drivers(id)",
                            "consignee_id INTEGER REFERENCES general_consignees(id)",
                            "consigner_id INTEGER REFERENCES general_consigners(id)",
                            "vehicle_owner_id INTEGER REFERENCES transport_vehicle_owners(id)",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS {acc_col};"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_billing_client_id ON misc_accounts (billing_client_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_vendor_id ON misc_accounts (vendor_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_driver_id ON misc_accounts (driver_id);"))

                        for vch_col in [
                            "billing_client_id INTEGER REFERENCES general_billing_clients(id)",
                            "vendor_id INTEGER REFERENCES general_vendors(id)",
                            "driver_id INTEGER REFERENCES transport_drivers(id)",
                            "is_void BOOLEAN DEFAULT FALSE",
                            "void_reason TEXT",
                            "voided_at TIMESTAMPTZ",
                            "voided_by INTEGER REFERENCES users(id)",
                            "lr_id INTEGER REFERENCES transport_lrs(id)",
                            "hire_challan_id INTEGER REFERENCES transport_hire_challans(id)",
                            "account_id INTEGER REFERENCES misc_accounts(id)",
                            "due_date DATE",
                            "credit_period_days INTEGER DEFAULT 30",
                            "paid_amount NUMERIC(12, 2) DEFAULT 0.00",
                            "balance_amount NUMERIC(12, 2) DEFAULT 0.00",
                            "payment_status VARCHAR(50) DEFAULT 'UNPAID'",
                            "gst_treatment VARCHAR(50) DEFAULT 'FCM'",
                            "place_of_supply VARCHAR(100)",
                            "party_gstin VARCHAR(15)",
                            "cost_center VARCHAR(100)",
                            "tax_breakup JSONB DEFAULT '{}'::jsonb",
                            "against_voucher_id INTEGER",
                            "note_category VARCHAR(50)",
                            "reason_code VARCHAR(50)",
                            "attachment_url TEXT",
                            "itc_eligibility VARCHAR(50) DEFAULT 'ELIGIBLE'",
                            "bank_statement_line_id INTEGER",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS {vch_col};"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_bank_statement_line_id ON accounts_vouchers (bank_statement_line_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_billing_client_id ON accounts_vouchers (billing_client_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_vendor_id ON accounts_vouchers (vendor_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_driver_id ON accounts_vouchers (driver_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_is_void ON accounts_vouchers (is_void);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_payment_status ON accounts_vouchers (payment_status);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_vouchers_due_date ON accounts_vouchers (due_date);"))
                        await t_conn.execute(text("ALTER TABLE transport_lrs ADD COLUMN IF NOT EXISTS is_billed BOOLEAN DEFAULT FALSE;"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_transport_lrs_is_billed ON transport_lrs (is_billed);"))

                        # Employee Master & Imprest Evolution
                        for emp_col in [
                            "employee_code VARCHAR(50)",
                            "department VARCHAR(100)",
                            "phone VARCHAR(50)",
                            "email VARCHAR(255)",
                            "pan VARCHAR(10)",
                            "aadhaar_number VARCHAR(20)",
                            "address TEXT",
                            "city VARCHAR(100)",
                            "state VARCHAR(100)",
                            "pincode VARCHAR(20)",
                            "emergency_contact_name VARCHAR(100)",
                            "emergency_contact_phone VARCHAR(50)",
                            "blood_group VARCHAR(10)",
                            "bank_name VARCHAR(100)",
                            "bank_account_number VARCHAR(50)",
                            "ifsc_code VARCHAR(20)",
                            "date_of_joining DATE",
                            "salary NUMERIC(12, 2) DEFAULT 0.00",
                            "is_imprest_active BOOLEAN DEFAULT FALSE",
                            "imprest_limit NUMERIC(12, 2) DEFAULT 0.00",
                            "imprest_account_id INTEGER REFERENCES misc_accounts(id)",
                            "is_active BOOLEAN DEFAULT TRUE",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE misc_employees ADD COLUMN IF NOT EXISTS {emp_col};"))
                        await t_conn.execute(text("ALTER TABLE misc_accounts ADD COLUMN IF NOT EXISTS employee_id INTEGER REFERENCES misc_employees(id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_employees_employee_code ON misc_employees (employee_code);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_employees_is_imprest_active ON misc_employees (is_imprest_active);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_misc_accounts_employee_id ON misc_accounts (employee_id);"))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS accounts_bill_allocations (
                                id SERIAL PRIMARY KEY,
                                voucher_id INTEGER NOT NULL REFERENCES accounts_vouchers(id) ON DELETE CASCADE,
                                invoice_id INTEGER NOT NULL REFERENCES accounts_vouchers(id) ON DELETE CASCADE,
                                allocated_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
                                tds_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
                                discount_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
                                total_settled NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
                                adjustment_type VARCHAR(50) NOT NULL DEFAULT 'AGAINST_REF',
                                notes TEXT,
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_bill_allocations_voucher_id ON accounts_bill_allocations (voucher_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_accounts_bill_allocations_invoice_id ON accounts_bill_allocations (invoice_id);"))
                        await t_conn.execute(text("UPDATE accounts_vouchers SET balance_amount = net_amount WHERE balance_amount IS NULL OR (balance_amount = 0.00 AND (paid_amount = 0.00 OR paid_amount IS NULL));"))
                        await t_conn.execute(text("UPDATE accounts_vouchers SET payment_status = 'UNPAID' WHERE payment_status IS NULL;"))
                        await t_conn.execute(text("UPDATE accounts_vouchers SET gst_treatment = 'FCM' WHERE gst_treatment IS NULL;"))
                        await t_conn.execute(text("ALTER TABLE accounts_voucher_items ADD COLUMN IF NOT EXISTS hsn_sac VARCHAR(20);"))
                        await t_conn.execute(text("ALTER TABLE accounts_voucher_items ADD COLUMN IF NOT EXISTS discount_amount NUMERIC(12, 2) DEFAULT 0.00;"))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS bank_statement_imports (
                                id SERIAL PRIMARY KEY,
                                company_bank_account_id INTEGER NOT NULL REFERENCES company_bank_accounts(id),
                                file_name VARCHAR(255) NOT NULL,
                                file_hash VARCHAR(64) NOT NULL,
                                uploaded_by_user_id INTEGER REFERENCES users(id),
                                total_rows INTEGER NOT NULL DEFAULT 0,
                                money_out_count INTEGER NOT NULL DEFAULT 0,
                                money_in_count INTEGER NOT NULL DEFAULT 0,
                                matched_count INTEGER NOT NULL DEFAULT 0,
                                ready_count INTEGER NOT NULL DEFAULT 0,
                                needs_decision_count INTEGER NOT NULL DEFAULT 0,
                                skipped_count INTEGER NOT NULL DEFAULT 0,
                                posted_count INTEGER NOT NULL DEFAULT 0,
                                opening_balance NUMERIC(14, 2),
                                closing_balance NUMERIC(14, 2),
                                status VARCHAR(50) NOT NULL DEFAULT 'IN_REVIEW',
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS bank_statement_lines (
                                id SERIAL PRIMARY KEY,
                                import_id INTEGER NOT NULL REFERENCES bank_statement_imports(id) ON DELETE CASCADE,
                                line_number INTEGER NOT NULL,
                                transaction_id VARCHAR(100),
                                value_date DATE NOT NULL,
                                txn_posted_date DATE,
                                cheque_number VARCHAR(100),
                                description TEXT NOT NULL,
                                cr_dr VARCHAR(10) NOT NULL,
                                amount NUMERIC(14, 2) NOT NULL,
                                available_balance NUMERIC(14, 2),
                                status VARCHAR(50) NOT NULL DEFAULT 'NEEDS_DECISION',
                                rule_applied VARCHAR(100),
                                matched_party_type VARCHAR(50),
                                matched_party_id INTEGER,
                                matched_party_name VARCHAR(255),
                                confidence_score NUMERIC(5, 2) DEFAULT 0.00,
                                question_prompt TEXT,
                                question_options JSONB DEFAULT '[]'::jsonb,
                                suggested_ledger_id INTEGER REFERENCES misc_accounts(id),
                                suggested_voucher_type VARCHAR(50),
                                contra_transfer_bank_account_id INTEGER REFERENCES company_bank_accounts(id),
                                bill_allocations JSONB DEFAULT '[]'::jsonb,
                                matched_voucher_id INTEGER REFERENCES accounts_vouchers(id),
                                created_voucher_id INTEGER REFERENCES accounts_vouchers(id),
                                skip_reason TEXT,
                                ignored_permanently BOOLEAN NOT NULL DEFAULT FALSE,
                                ignore_reason TEXT,
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS master_aliases (
                                id SERIAL PRIMARY KEY,
                                alias_text VARCHAR(255) NOT NULL,
                                master_type VARCHAR(50) NOT NULL,
                                master_id INTEGER NOT NULL,
                                master_name VARCHAR(255) NOT NULL,
                                upi_id VARCHAR(100),
                                created_by_user_id INTEGER REFERENCES users(id),
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_bank_statement_imports_account ON bank_statement_imports(company_bank_account_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_bank_statement_lines_import ON bank_statement_lines(import_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_bank_statement_lines_status ON bank_statement_lines(status);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_master_aliases_text ON master_aliases(alias_text);"))

                        # E-Invoicing Records Schema Evolution
                        await t_conn.execute(text("""
                            CREATE TABLE IF NOT EXISTS einvoicing_records (
                                id SERIAL PRIMARY KEY,
                                voucher_id INTEGER UNIQUE NOT NULL REFERENCES accounts_vouchers(id),
                                irn VARCHAR(64) UNIQUE NOT NULL,
                                ack_number VARCHAR(50) NOT NULL,
                                ack_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                                signed_invoice TEXT,
                                signed_qr_code TEXT,
                                status VARCHAR(20) NOT NULL DEFAULT 'GENERATED',
                                cancel_reason VARCHAR(100),
                                cancel_remarks TEXT,
                                cancelled_at TIMESTAMPTZ,
                                taxpayer_gstin VARCHAR(15),
                                legal_name VARCHAR(255),
                                trade_name VARCHAR(255),
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            );
                        """))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_einvoicing_records_voucher_id ON einvoicing_records (voucher_id);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_einvoicing_records_irn ON einvoicing_records (irn);"))
                        await t_conn.execute(text("CREATE INDEX IF NOT EXISTS ix_einvoicing_records_status ON einvoicing_records (status);"))
                        for einv_col in [
                            "taxpayer_gstin VARCHAR(15)",
                            "legal_name VARCHAR(255)",
                            "trade_name VARCHAR(255)",
                            "cancel_reason VARCHAR(100)",
                            "cancel_remarks TEXT",
                            "cancelled_at TIMESTAMPTZ",
                            "signed_invoice TEXT",
                            "signed_qr_code TEXT",
                        ]:
                            await t_conn.execute(text(f"ALTER TABLE einvoicing_records ADD COLUMN IF NOT EXISTS {einv_col};"))

                        # Seed default Load Types if empty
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
                                    {"name": lt_name, "code": lt_code, "desc": lt_desc}
                                )

                        # Ensure at least one default branch exists
                        br_check = await t_conn.execute(text("SELECT id FROM profile_branches ORDER BY is_head_office DESC, id ASC LIMIT 1;"))
                        default_branch_id = br_check.scalar()
                        if not default_branch_id:
                            cs_res = await t_conn.execute(text("SELECT company_name, city, state, address, pincode, phone, email, gstin FROM company_settings LIMIT 1;"))
                            cs_row = cs_res.fetchone()
                            c_name = cs_row[0] if cs_row and cs_row[0] else "Head Office"
                            c_city = cs_row[1] if cs_row and cs_row[1] else "Headquarters"
                            c_state = cs_row[2] if cs_row and cs_row[2] else "Delhi"
                            ins_br = await t_conn.execute(
                                text("""
                                    INSERT INTO profile_branches (code, name, city, state, is_head_office, is_active, created_at, updated_at)
                                    VALUES ('HQ', :name, :city, :state, true, true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                                    RETURNING id;
                                """),
                                {"name": f"{c_name} (HQ)", "city": c_city, "state": c_state}
                            )
                            default_branch_id = ins_br.scalar()

                        # Backfill existing unassigned records to default branch
                        if default_branch_id:
                            for tbl in [
                                "transport_lrs", "transport_jobs", "transport_hire_challans",
                                "accounts_vouchers", "settings_series_masters",
                                "general_billing_clients", "general_consignees", "general_consigners", "general_locations", "general_vendors"
                            ]:
                                await t_conn.execute(
                                    text(f"UPDATE {tbl} SET issuing_office_id = :bid WHERE issuing_office_id IS NULL;"),
                                    {"bid": default_branch_id}
                                )
                            await t_conn.execute(
                                text("UPDATE settings_user_activities SET office_id = :bid WHERE office_id IS NULL;"),
                                {"bid": default_branch_id}
                            )
                            # Backfill user_office_assignments for existing users with no assignments
                            await t_conn.execute(
                                text("""
                                    INSERT INTO user_office_assignments (user_id, office_id, is_default, created_at)
                                    SELECT u.id, :bid, true, CURRENT_TIMESTAMP
                                    FROM users u
                                    WHERE NOT EXISTS (
                                        SELECT 1 FROM user_office_assignments uoa WHERE uoa.user_id = u.id
                                    );
                                """),
                                {"bid": default_branch_id}
                            )

                        await t_conn.execute(
                            text("UPDATE users SET is_active = true WHERE lower(email) = lower(:email);"),
                            {"email": settings.DEMO_ADMIN_EMAIL.lower().strip()}
                        )

                    # Enterprise Multi-Company (Issuing Office) Schema Evolution in its own committed txn
                    # with per-table/per-index savepoints inside ensure_company_isolation_schema.
                    async with t_engine.begin() as iso_conn:
                        await iso_conn.execute(text("SELECT pg_advisory_xact_lock(84729105);"))
                        from app.tenant_db.migrations.company_isolation_migration import ensure_company_isolation_schema
                        await ensure_company_isolation_schema(iso_conn)

                    # Safe lineage-based historical data backfill + Tally Chart of Accounts sync per office
                    try:
                        from app.core.database import get_tenant_session_maker
                        t_session_maker = get_tenant_session_maker(t_db)
                        async with t_session_maker() as t_session:
                            from app.tenant_db.migrations.company_isolation_migration import backfill_historical_company_isolation
                            await backfill_historical_company_isolation(t_session)
                            from app.modules.accounts.master_ledger_service import ensure_unified_creditor_vendors
                            await ensure_unified_creditor_vendors(t_session)
                            await t_session.commit()
                    except Exception as s_err:
                        logger.exception("Notice: Multi-company migration & COA seeding on %s: %s", t_db, s_err)

                    # Performance indexes for high-traffic filter, join & sort columns
                    async with t_engine.begin() as idx_conn:
                        await idx_conn.execute(text("SELECT pg_advisory_xact_lock(84729106);"))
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
                        ]
                        for idx_sql in perf_indexes:
                            await idx_conn.execute(text(idx_sql))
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

# Cache-Control middleware: adds browser/CDN caching hints to read-only GET endpoints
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
app.include_router(profile_router)
app.include_router(transport_router)

import asyncio
import logging
import sys
from pathlib import Path

backend_dir = str(Path(__file__).resolve().parent.parent.parent.parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from sqlalchemy import select, text
from app.core.config import settings
from app.core.database import ControlSessionLocal, get_tenant_engine
from app.control.models import Tenant
from app.tenant_db.base import TenantBase
import app.tenant_db.models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("trip_expense_advance.migration")

POSTGRES_DDL_STATEMENTS = [
    # fleet_trip_expenses enhancements
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS issuing_office_id INTEGER REFERENCES profile_branches(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS series_id INTEGER REFERENCES settings_series_masters(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS hire_challan_id INTEGER REFERENCES transport_hire_challans(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS vendor_id INTEGER REFERENCES general_vendors(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS driver_account_id INTEGER REFERENCES misc_accounts(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS credit_account_id INTEGER REFERENCES misc_accounts(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS from_date DATE;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS to_date DATE;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS opening_km INTEGER;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS closing_km INTEGER;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS total_km INTEGER;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS advance_total NUMERIC(12, 2) NOT NULL DEFAULT 0;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS driver_expense_total NUMERIC(12, 2) NOT NULL DEFAULT 0;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS fastag_amount NUMERIC(12, 2) NOT NULL DEFAULT 0;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS net_settlement_amount NUMERIC(12, 2) NOT NULL DEFAULT 0;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS driver_outstanding_balance NUMERIC(12, 2) NOT NULL DEFAULT 0;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS is_settlement BOOLEAN NOT NULL DEFAULT FALSE;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS settlement_allocations JSONB DEFAULT '[]'::jsonb;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS voucher_id INTEGER REFERENCES accounts_vouchers(id);",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS is_void BOOLEAN NOT NULL DEFAULT FALSE;",
    "ALTER TABLE fleet_trip_expenses ADD COLUMN IF NOT EXISTS created_by_user_id INTEGER;",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_expenses_hc_id ON fleet_trip_expenses (hire_challan_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_expenses_vendor_id ON fleet_trip_expenses (vendor_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_expenses_voucher_id ON fleet_trip_expenses (voucher_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_expenses_is_void ON fleet_trip_expenses (is_void);",
    # fleet_trip_advances enhancements
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS issuing_office_id INTEGER REFERENCES profile_branches(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS series_id INTEGER REFERENCES settings_series_masters(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS hire_challan_id INTEGER REFERENCES transport_hire_challans(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS vendor_id INTEGER REFERENCES general_vendors(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS driver_account_id INTEGER REFERENCES misc_accounts(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS debit_account_id INTEGER REFERENCES misc_accounts(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS employee_id INTEGER REFERENCES misc_employees(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS company_bank_account_id INTEGER REFERENCES company_bank_accounts(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS payment_type VARCHAR(50) NOT NULL DEFAULT 'TRIP_ADVANCE';",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS transaction_type VARCHAR(50) NOT NULL DEFAULT 'BANK_PAYMENT';",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS instrument_type VARCHAR(30);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS instrument_number VARCHAR(100);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS trip_expense_id INTEGER REFERENCES fleet_trip_expenses(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS voucher_id INTEGER REFERENCES accounts_vouchers(id);",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS is_void BOOLEAN NOT NULL DEFAULT FALSE;",
    "ALTER TABLE fleet_trip_advances ADD COLUMN IF NOT EXISTS created_by_user_id INTEGER;",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_advances_hc_id ON fleet_trip_advances (hire_challan_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_advances_vendor_id ON fleet_trip_advances (vendor_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_advances_te_id ON fleet_trip_advances (trip_expense_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_advances_voucher_id ON fleet_trip_advances (voucher_id);",
    "CREATE INDEX IF NOT EXISTS ix_fleet_trip_advances_is_void ON fleet_trip_advances (is_void);",
    # accounts_vouchers columns required when creating TripAdvance / TripExpense vouchers directly
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS issuing_office_id INTEGER REFERENCES profile_branches(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS company_bank_account_id INTEGER REFERENCES company_bank_accounts(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS company_vehicle_id INTEGER REFERENCES transport_company_vehicles(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS billing_client_id INTEGER REFERENCES general_billing_clients(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS vendor_id INTEGER REFERENCES general_vendors(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS driver_id INTEGER REFERENCES transport_drivers(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS lr_id INTEGER REFERENCES transport_lrs(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS hire_challan_id INTEGER REFERENCES transport_hire_challans(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS account_id INTEGER REFERENCES misc_accounts(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS is_void BOOLEAN DEFAULT FALSE;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS void_reason TEXT;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS voided_at TIMESTAMPTZ;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS voided_by INTEGER REFERENCES users(id);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS due_date DATE;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS credit_period_days INTEGER DEFAULT 30;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS paid_amount NUMERIC(12, 2) DEFAULT 0.00;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS balance_amount NUMERIC(12, 2) DEFAULT 0.00;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS payment_status VARCHAR(50) DEFAULT 'UNPAID';",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS gst_treatment VARCHAR(50) DEFAULT 'FCM';",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS place_of_supply VARCHAR(100);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS party_gstin VARCHAR(15);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS cost_center VARCHAR(100);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS note_category VARCHAR(50);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS reason_code VARCHAR(50);",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS tax_breakup JSONB DEFAULT '{}'::jsonb;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS against_voucher_id INTEGER;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS attachment_url TEXT;",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS itc_eligibility VARCHAR(50) DEFAULT 'ELIGIBLE';",
    "ALTER TABLE accounts_vouchers ADD COLUMN IF NOT EXISTS bank_statement_line_id INTEGER;",
]


async def run_migration():
    logger.info("Starting Trip Expense & Trip Advance schema migration...")
    try:
        async with ControlSessionLocal() as c_session:
            stmt = select(Tenant.db_name)
            result = await c_session.execute(stmt)
            tenant_dbs = list(result.scalars().all())
    except Exception as e:
        logger.warning(f"Control database not accessible ({e}), using default company tenant db")
        tenant_dbs = []

    demo_db = f"panther_tenant_{settings.DEMO_COMPANY_CODE.lower()}"
    if demo_db not in tenant_dbs:
        tenant_dbs.append(demo_db)

    for db_name in tenant_dbs:
        logger.info(f"Migrating tenant database: {db_name}")
        engine = get_tenant_engine(db_name)
        try:
            async with engine.begin() as conn:
                await conn.run_sync(TenantBase.metadata.create_all)
                for col_sql in POSTGRES_DDL_STATEMENTS:
                    try:
                        await conn.execute(text(col_sql))
                    except Exception as inner_e:
                        logger.warning(f"Notice on statement {col_sql}: {inner_e}")
            logger.info(f"Successfully migrated {db_name}")
        except Exception as e:
            logger.error(f"Error migrating {db_name}: {e}")


if __name__ == "__main__":
    asyncio.run(run_migration())

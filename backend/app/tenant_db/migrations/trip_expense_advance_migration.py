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

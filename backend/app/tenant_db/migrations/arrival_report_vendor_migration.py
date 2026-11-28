import asyncio
import logging
import os
import sys
from pathlib import Path

backend_dir = str(Path(__file__).resolve().parent.parent.parent.parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from sqlalchemy import select, text
from app.core.config import settings
from app.core.database import control_engine, ControlSessionLocal, get_tenant_engine
from app.control.models import Tenant
from app.tenant_db.base import TenantBase
import app.tenant_db.models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("arrival_report_vendor.migration")

async def run_migration():
    logger.info("Starting Arrival Report vendor, delivery time, goods condition & accounting vouchers migration...")
    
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

    logger.info(f"Target tenant databases: {tenant_dbs}")

    for db_name in tenant_dbs:
        logger.info(f"Migrating tenant database: {db_name}")
        engine = get_tenant_engine(db_name)
        try:
            async with engine.begin() as conn:
                await conn.run_sync(TenantBase.metadata.create_all)
                for col_sql in [
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS vendor_id INTEGER REFERENCES general_vendors(id);",
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS vendor_name VARCHAR(255);",
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS delivered_time VARCHAR(20);",
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS goods_condition VARCHAR(50) DEFAULT 'CORRECT';",
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS debit_note_voucher_id INTEGER REFERENCES accounts_vouchers(id);",
                    "ALTER TABLE transport_arrival_reports ADD COLUMN IF NOT EXISTS credit_note_voucher_id INTEGER REFERENCES accounts_vouchers(id);",
                    "CREATE INDEX IF NOT EXISTS ix_transport_arrival_reports_vendor_id ON transport_arrival_reports (vendor_id);",
                ]:
                    try:
                        await conn.execute(text(col_sql))
                    except Exception as inner_e:
                        logger.warning(f"Notice on statement {col_sql}: {inner_e}")
            logger.info(f"Successfully migrated {db_name}")
        except Exception as e:
            logger.error(f"Error migrating {db_name}: {e}")

if __name__ == "__main__":
    asyncio.run(run_migration())

import asyncio
import logging
import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = str(Path(__file__).resolve().parent.parent.parent.parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from sqlalchemy import select, text
from app.core.config import settings
from app.core.database import control_engine, ControlSessionLocal, get_tenant_engine, close_all_connections
from app.control.models import Tenant
from app.tenant_db.base import TenantBase
import app.tenant_db.models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("consignee_location.migration")

async def run_migration():
    logger.info("Starting consignee & consigner location_id migration across all tenant databases...")
    
    # 1. Fetch all tenant DBs from control plane
    async with ControlSessionLocal() as c_session:
        stmt = select(Tenant.db_name)
        result = await c_session.execute(stmt)
        tenant_dbs = list(result.scalars().all())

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
                await conn.execute(text("ALTER TABLE general_consignees ADD COLUMN IF NOT EXISTS location_id INTEGER REFERENCES general_locations(id);"))
                await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_general_consignees_location_id ON general_consignees (location_id);"))
                await conn.execute(text("ALTER TABLE general_consigners ADD COLUMN IF NOT EXISTS location_id INTEGER REFERENCES general_locations(id);"))
                await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_general_consigners_location_id ON general_consigners (location_id);"))
            logger.info(f"Successfully migrated {db_name}")
        except Exception as e:
            logger.error(f"Error migrating {db_name}: {e}")

    await close_all_connections()
    logger.info("Consignee & Consigner location migration complete!")

if __name__ == "__main__":
    asyncio.run(run_migration())

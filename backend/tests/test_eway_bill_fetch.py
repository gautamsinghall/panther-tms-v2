import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.errors import AppException
from app.tenant_db.models import TenantBase, CompanySetting
from app.modules.transport.service import fetch_live_eway_bill


@pytest.mark.asyncio
async def test_fetch_live_eway_bill_validation_expiry_cancelled_and_mapping():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(TenantBase.metadata.create_all)

        async with async_session() as session:
            session.add(
                CompanySetting(
                    company_name="Panther Logistics",
                    gstin="07AAACR5055K1Z1",
                    ewb_username="api_user",
                    ewb_password="api_password",
                    ewb_gstin="07AAACR5055K1Z1",
                    gsp_client_id_override="cid",
                    gsp_client_secret_override="csec",
                )
            )
            await session.commit()

            # 1. Invalid E-Way Bill format rejected immediately
            with pytest.raises(AppException) as bad_err:
                await fetch_live_eway_bill(session, "12345")
            assert bad_err.value.error_code == "INVALID_EWB"

            def _mock_client(ewb_payload, ewb_status=200):
                tok_resp = MagicMock(status_code=200)
                tok_resp.json.return_value = {"access_token": "tok-123"}
                ewb_resp = MagicMock(status_code=ewb_status)
                ewb_resp.json.return_value = ewb_payload
                cli = AsyncMock()
                cli.post.return_value = tok_resp
                cli.get.return_value = ewb_resp
                cli.__aenter__.return_value = cli
                return cli

            # 2. Valid active E-Way Bill returns mapped fields and is_expired=False
            valid_payload = {
                "success": True,
                "result": {
                    "ewbNo": 241001928374,
                    "ewayBillNo": "241001928374",
                    "ewayBillDate": "23/12/2026 10:00:00 AM",
                    "validUpto": "31/12/2099 11:59:00 PM",
                    "docNo": "INV-2026-88",
                    "docDate": "23/12/2026",
                    "totInvValue": 145000.5,
                    "fromTrdName": "SolarGrid Mfg",
                    "fromPlace": "Noida",
                    "fromPincode": 201301,
                    "toTrdName": "Western Hub",
                    "toPlace": "Mumbai",
                    "toPincode": 400001,
                    "transporterName": "Panther Roadways",
                    "status": "ACT",
                    "VehiclListDetails": [{"vehicleNo": "MH12AB1234"}],
                    "itemList": [{"productName": "Solar Panels", "productDesc": "550W", "hsnCode": "8541", "quantity": 18.5, "qtyUnit": "MTS"}],
                },
            }
            with patch("app.modules.transport.service.httpx.AsyncClient", return_value=_mock_client(valid_payload)):
                res = await fetch_live_eway_bill(session, "2410-0192-8374")
                assert res["eway_bill_number"] == "241001928374"
                assert res["invoice_no"] == "INV-2026-88"
                assert res["invoice_value"] == 145000.5
                assert res["vehicle_number"] == "MH12AB1234"
                assert res["actual_weight"] == 18.5
                assert res["is_expired"] is False

            # 3. Expired E-Way Bill flags is_expired=True
            expired_payload = {
                "success": True,
                "result": {**valid_payload["result"], "validUpto": "01/01/2020 11:59:00 PM"},
            }
            with patch("app.modules.transport.service.httpx.AsyncClient", return_value=_mock_client(expired_payload)):
                exp_res = await fetch_live_eway_bill(session, "241001928374")
                assert exp_res["is_expired"] is True

            # 4. Cancelled E-Way Bill raises EWB_CANCELLED
            cancelled_payload = {
                "success": True,
                "result": {**valid_payload["result"], "status": "CNL"},
            }
            with patch("app.modules.transport.service.httpx.AsyncClient", return_value=_mock_client(cancelled_payload)):
                with pytest.raises(AppException) as cnl_err:
                    await fetch_live_eway_bill(session, "241001928374")
                assert cnl_err.value.error_code == "EWB_CANCELLED"

            # 5. PIN search & approval creation contracts (Location, Consigner, Consignee, MarketVehicle)
            from app.tenant_db.models import Branch, Location, User
            from app.modules.general.router import search_locations
            from app.modules.general.service import create_consigner, create_consignee
            from app.modules.general.schemas import ConsignerCreate, ConsigneeCreate
            from app.modules.transport.service import create_market_vehicle
            from app.modules.transport.schemas import MarketVehicleCreate

            b1 = Branch(id=1, code="DEL", name="Delhi", is_head_office=True, is_active=True)
            admin = User(id=1, email="admin@test.com", password_hash="x", full_name="Admin", role="COMPANY_ADMIN", is_active=True)
            pin_loc = Location(city_name="Noida", state="Uttar Pradesh", pincode="201301", country="India", is_active=True)
            session.add_all([b1, admin, pin_loc])
            await session.commit()

            pin_hits = await search_locations(q="201301", limit=20, current_user=admin, current_office=b1, db=session)
            assert any(l.id == pin_loc.id and l.pincode == "201301" for l in pin_hits)

            cons = await create_consigner(
                session,
                ConsignerCreate(name="SolarGrid Mfg", gstin="09AAACR5055K1Z2", pan="AAACR5055K", location_id=pin_loc.id, city="Noida", state="Uttar Pradesh", pincode="201301"),
                office_id=1,
            )
            cons_e = await create_consignee(
                session,
                ConsigneeCreate(name="Western Hub", gstin="27AAACW1234F1Z5", pan="AAACW1234F", city="Mumbai", state="Maharashtra", pincode="400001"),
                office_id=1,
            )
            mv = await create_market_vehicle(
                session,
                MarketVehicleCreate(vehicle_number="MH12AB1234", vehicle_type="Commercial Truck", ownership_type="Market Vehicle"),
                office_id=1,
            )
            assert cons.gstin == "09AAACR5055K1Z2"
            assert cons_e.gstin == "27AAACW1234F1Z5"
            assert mv.vehicle_number == "MH12AB1234"
    finally:
        await engine.dispose()

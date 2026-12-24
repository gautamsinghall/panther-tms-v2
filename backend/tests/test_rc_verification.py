"""Tests for Logitrack Vahan RC verification response parsing."""
import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.integrations.rc_verification.client import RcClient  # noqa: E402
from app.modules.profile.schemas import RCLookupResponse  # noqa: E402


@pytest.mark.asyncio
async def test_verify_rc_parses_logitrack_success_data_envelope():
    mock_payload = {
        "success": True,
        "data": {
            "registrationNumber": "MH12AB1234",
            "ownerName": "PANTHER LOGISTICS",
            "vehicleClass": "Goods Carrier",
            "fuelType": "DIESEL",
            "engineNumber": "ENG998877",
            "chassisNumber": "CHS112233",
            "registrationDate": "2026-12-24",
            "fitnessUpto": "2028-12-24",
        },
    }
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = mock_payload

    mock_http = AsyncMock()
    mock_http.post.return_value = mock_resp
    mock_http.__aenter__.return_value = mock_http
    mock_http.__aexit__.return_value = None

    client = RcClient()
    with patch("app.integrations.rc_verification.client.httpx.AsyncClient", return_value=mock_http):
        res = await client.verify_rc("mh-12-ab-1234", api_key="test-key", api_url="https://example.com/v1/vehicle-info")

    parsed = RCLookupResponse(**res)
    assert parsed.success is True
    assert parsed.vehicle_number == "MH12AB1234"
    assert parsed.owner_name == "PANTHER LOGISTICS"
    assert parsed.vehicle_class == "Goods Carrier"
    assert parsed.fuel_type == "DIESEL"
    assert parsed.engine_number == "ENG998877"
    assert parsed.chassis_number == "CHS112233"
    assert parsed.registration_date == "2026-12-24"
    assert parsed.fitness_expiry == "2028-12-24"


@pytest.mark.asyncio
async def test_verify_rc_respects_explicit_failure_and_electric_norms():
    fail_resp = MagicMock(status_code=200)
    fail_resp.json.return_value = {"success": False, "message": "Record not found"}

    ev_resp = MagicMock(status_code=200)
    ev_resp.json.return_value = {
        "success": True,
        "data": {
            "registrationNumber": "DL01EV0001",
            "fuelType": "ELECTRIC",
        },
    }

    mock_http = AsyncMock()
    mock_http.post.side_effect = [fail_resp, ev_resp]
    mock_http.__aenter__.return_value = mock_http
    mock_http.__aexit__.return_value = None

    client = RcClient()
    with patch("app.integrations.rc_verification.client.httpx.AsyncClient", return_value=mock_http):
        failed = await client.verify_rc("DL01EV0001", api_key="test-key", api_url="https://example.com/v1/vehicle-info")
        ev_ok = await client.verify_rc("DL01EV0001", api_key="test-key", api_url="https://example.com/v1/vehicle-info")

    assert failed["success"] is False
    assert "Record not found" in failed["message"]
    assert ev_ok["success"] is True
    assert ev_ok["fuel_type"] == "ELECTRIC"
    assert ev_ok["emission_norms"] == "EV"

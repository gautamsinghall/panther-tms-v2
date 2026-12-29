"""Tests for the read-only /api/v1/internal/wa/* TMS router."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import os
import sys

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.auth.dependencies import get_current_office, get_current_user
from app.control.models import ControlBase, Plan, Tenant
from app.core.database import get_control_db
from app.core.errors import register_error_handlers
from app.modules.internal_wa.router import router as internal_wa_router
from app.tenant_db.models import (
    Branch,
    Driver,
    LR,
    LoadingSlip,
    Location,
    PODRecord,
    Role,
    RolePermission,
    TenantBase,
    User,
    UserOfficeAssignment,
)
from app.tenant_db.session import get_current_tenant, get_tenant_db


WA_SECRET = "test-wa-service-secret-32-chars-minimum"


def _make_service_token(
    tenant_id: str = "demo123456",
    user_id: int | None = None,
    secret: str = WA_SECRET,
    scope: str | None = None,
) -> str:
    payload = {
        "iss": "panther-whatsapp-ai",
        "type": "wa_service",
        "tenant_id": tenant_id,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    if user_id is not None:
        payload["user_id"] = user_id
    if scope is not None:
        payload["scope"] = scope
    return jwt.encode(payload, secret, algorithm="HS256")


@pytest.fixture
def wa_internal_app(monkeypatch):
    import asyncio

    monkeypatch.setenv("WA_INTERNAL_API_ENABLED", "true")
    monkeypatch.setenv("WA_SERVICE_SECRET", WA_SECRET)

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False, future=True)
    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def _seed():
        async with engine.begin() as conn:
            await conn.run_sync(ControlBase.metadata.create_all)
            await conn.run_sync(TenantBase.metadata.create_all)

        async with session_maker() as db:
            plan = Plan(id=1, code="PRO", name="Pro")
            tenant = Tenant(
                id=1,
                tenant_id="demo123456",
                company_code="DEMOLOGISTICS",
                company_name="Demo Logistics Pvt Ltd",
                db_name=":memory:",
                status="ACTIVE",
                plan_id=1,
                admin_email="admin@demo.com",
            )
            b_del = Branch(id=101, code="DEL", name="DEL Delhi", city="Delhi", state="Delhi", is_head_office=True, is_active=True)
            b_mum = Branch(id=102, code="MUM", name="MUM Mumbai", city="Mumbai", state="Maharashtra", is_head_office=False, is_active=True)
            loc_del = Location(id=1, location_code="DEL", city_name="Delhi", state="Delhi", is_active=True)
            loc_jai = Location(id=2, location_code="JAI", city_name="Jaipur", state="Rajasthan", is_active=True)

            emp_role = Role(id=10, name="Dispatcher")
            perm1 = RolePermission(role_id=10, module="transport", feature="lr_booking", permission="view", is_allowed=True)
            perm2 = RolePermission(role_id=10, module="transport", feature="pod_records", permission="view", is_allowed=True)
            perm3 = RolePermission(role_id=10, module="transport", feature="loading_slip", permission="view", is_allowed=True)

            admin = User(id=1, email="admin@demo.com", password_hash="x", full_name="Owner Admin", role="COMPANY_ADMIN", is_active=True)
            emp = User(id=2, email="emp@demo.com", password_hash="x", full_name="Delhi Staff", role="EMPLOYEE", role_id=10, is_active=True)
            inactive = User(id=3, email="old@demo.com", password_hash="x", full_name="Inactive User", role="EMPLOYEE", is_active=False)
            multi_emp = User(id=4, email="multi@demo.com", password_hash="x", full_name="All Branch Staff", role="EMPLOYEE", role_id=10, is_active=True)

            assign = UserOfficeAssignment(user_id=2, office_id=101, role_id=10, is_default=True)
            assign_m1 = UserOfficeAssignment(user_id=4, office_id=101, role_id=10, is_default=True)
            assign_m2 = UserOfficeAssignment(user_id=4, office_id=102, role_id=10, is_default=False)

            drv1 = Driver(id=1, name="Raju Driver", phone="+91 98111 22233", license_number="DL-DRV-1", is_active=True)
            drv_dup1 = Driver(id=2, name="Dup A", phone="9822233344", license_number="DL-DUP-1", is_active=True)
            drv_dup2 = Driver(id=3, name="Dup B", phone="09822233344", license_number="DL-DUP-2", is_active=True)

            today = date.today()
            lr1 = LR(
                id=1, lr_number="LR-1001", lr_date=today, issuing_office_id=101,
                origin_location_id=1, destination_location_id=2,
                vehicle_number="DL01AB1234", driver_id=1, driver_phone="9811122233", booking_status="Booked", status="CONFIRMED",
            )
            lr2 = LR(
                id=2, lr_number="LR-1002", lr_date=today, issuing_office_id=102,
                origin_location_id=1, destination_location_id=2,
                vehicle_number="MH01CD5678", booking_status="In Transit", status="CONFIRMED",
            )
            pod_verified = PODRecord(
                id=1, pod_number="POD-1", lr_id=2, delivery_date=today,
                receiver_name="Ramesh", verification_status="VERIFIED", issuing_office_id=102,
            )
            slip1 = LoadingSlip(
                id=1, slip_number="LS-101", slip_date=today, issuing_office_id=101,
                vehicle_number="DL01AB1234", phone="9999999999", lr_id=1,
                loading_point="Delhi", unloading_point="Jaipur", total_freight=Decimal("15000.00"),
            )

            db.add_all([plan, tenant, b_del, b_mum, loc_del, loc_jai, emp_role, perm1, perm2, perm3, admin, emp, inactive, multi_emp, assign, assign_m1, assign_m2, drv1, drv_dup1, drv_dup2, lr1, lr2, pod_verified, slip1])
            await db.commit()
            return tenant, admin

    tenant_obj, admin_user = asyncio.run(_seed())

    app = FastAPI()
    register_error_handlers(app)
    app.include_router(internal_wa_router, prefix="/api/v1")

    async def _override_tenant():
        return tenant_obj

    async def _override_db():
        async with session_maker() as s:
            yield s

    async def _override_curr_user():
        return admin_user

    async def _override_curr_office():
        return None

    app.dependency_overrides[get_current_tenant] = _override_tenant
    app.dependency_overrides[get_tenant_db] = _override_db
    app.dependency_overrides[get_control_db] = _override_db
    app.dependency_overrides[get_current_user] = _override_curr_user
    app.dependency_overrides[get_current_office] = _override_curr_office

    with TestClient(app) as client:
        yield client, monkeypatch

    asyncio.run(engine.dispose())


def test_disabled_flag_blocks_all_requests(wa_internal_app):
    client, monkeypatch = wa_internal_app
    monkeypatch.setenv("WA_INTERNAL_API_ENABLED", "false")
    res = client.get(
        "/api/v1/internal/wa/context/users",
        headers={"X-WA-Service-Token": _make_service_token(), "X-Tenant-ID": "demo123456"},
    )
    assert res.status_code == 403


def test_invalid_or_missing_service_token_rejected(wa_internal_app):
    client, _ = wa_internal_app
    res1 = client.get("/api/v1/internal/wa/context/users", headers={"X-Tenant-ID": "demo123456"})
    assert res1.status_code == 401

    bad_tok = _make_service_token(secret="wrong-secret-00000000000000000000")
    res2 = client.get(
        "/api/v1/internal/wa/context/users",
        headers={"X-WA-Service-Token": bad_tok, "X-Tenant-ID": "demo123456"},
    )
    assert res2.status_code == 401


def test_inactive_user_and_unassigned_branch_blocked(wa_internal_app):
    client, _ = wa_internal_app
    res_inactive = client.get(
        "/api/v1/internal/wa/context/user/3",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=3),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "3",
        },
    )
    assert res_inactive.status_code == 403

    res_branch = client.get(
        "/api/v1/internal/wa/lr-count",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=2),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "2",
            "X-Office-ID": "102",
        },
    )
    assert res_branch.status_code == 403

    res_all = client.get(
        "/api/v1/internal/wa/lr-count",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=2),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "2",
            "X-Office-ID": "all",
        },
    )
    assert res_all.status_code == 403


def test_admin_and_employee_scoped_endpoints(wa_internal_app):
    client, _ = wa_internal_app
    # Admin all-offices LR count
    res_admin = client.get(
        "/api/v1/internal/wa/lr-count",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=1),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "1",
            "X-Office-ID": "all",
        },
    )
    assert res_admin.status_code == 200
    body = res_admin.json()
    assert body["total"] == 2
    assert body["by_booking_status"]["Booked"] == 1
    assert body["by_booking_status"]["In Transit"] == 1

    # Employee scoped to DEL (101)
    res_emp = client.get(
        "/api/v1/internal/wa/lr-count",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=2),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "2",
        },
    )
    assert res_emp.status_code == 200
    assert res_emp.json()["total"] == 1

    # Pending PODs (LR-1001 has no PODRecord; LR-1002 is VERIFIED)
    res_pod = client.get(
        "/api/v1/internal/wa/pending-pods",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=1),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "1",
            "X-Office-ID": "all",
        },
    )
    assert res_pod.status_code == 200
    assert res_pod.json()["total_pending"] == 1
    assert res_pod.json()["items"][0]["lr_number"] == "LR-1001"
    assert res_pod.json()["items"][0]["pod_status"] == "NOT_UPLOADED"

    # Loading slips for today
    res_ls = client.get(
        "/api/v1/internal/wa/loading-slips",
        headers={
            "X-WA-Service-Token": _make_service_token(user_id=2),
            "X-Tenant-ID": "demo123456",
            "X-TMS-User-ID": "2",
        },
    )
    assert res_ls.status_code == 200
    assert res_ls.json()["total"] == 1
    assert res_ls.json()["items"][0]["slip_number"] == "LS-101"


def test_permissions_multibranch_driver_and_handoff(wa_internal_app):
    client, _ = wa_internal_app

    # 1. Context returns custom role, permissions, and allowed_office_ids
    ctx_emp = client.get(
        "/api/v1/internal/wa/context/user/2",
        headers={"X-WA-Service-Token": _make_service_token(user_id=2), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "2"},
    )
    assert ctx_emp.status_code == 200
    ctx_body = ctx_emp.json()
    u2 = ctx_body["user"]
    assert u2["role"] == "EMPLOYEE"
    assert u2["custom_role_name"] == "Dispatcher"
    assert u2["is_admin"] is False
    assert u2["is_active"] is True
    assert u2["all_branches_access"] is False
    assert u2["allowed_office_ids"] == [101]
    assert isinstance(u2["allowed_modules"], list)
    assert isinstance(u2["allowed_features"], list)
    assert len(u2["permissions"]) == 3
    assert len(u2["assigned_offices"]) == 1
    assert ctx_body["active_office"]["id"] == 101
    assert ctx_body["tenant"]["tenant_id"] == "demo123456"
    assert ctx_body["tms_access_token"]

    # 2. Multi-branch staff gets combined authorized branches & single-branch fails unauthorized branch
    res_multi = client.get(
        "/api/v1/internal/wa/lr-count",
        headers={"X-WA-Service-Token": _make_service_token(user_id=4), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "4", "X-Office-ID": "multi"},
    )
    assert res_multi.status_code == 200
    assert res_multi.json()["total"] == 2

    res_forbid = client.get(
        "/api/v1/internal/wa/lr-count?office_ids=101,102",
        headers={"X-WA-Service-Token": _make_service_token(user_id=2), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "2"},
    )
    assert res_forbid.status_code == 403

    # 3. Driver phone matching (strict normalization + NO_MATCH + DUPLICATE_PHONE)
    drv_ok = client.get(
        "/api/v1/internal/wa/driver-trips?phone=919811122233",
        headers={"X-WA-Service-Token": _make_service_token(user_id=2), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "2"},
    )
    assert drv_ok.status_code == 200
    assert drv_ok.json()["matched"] is True
    assert drv_ok.json()["assigned_vehicle"] == "DL01AB1234"
    assert len(drv_ok.json()["trips"]) == 1

    drv_none = client.get(
        "/api/v1/internal/wa/driver-trips?phone=919999999999",
        headers={"X-WA-Service-Token": _make_service_token(user_id=2), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "2"},
    )
    assert drv_none.json()["matched"] is False
    assert drv_none.json()["reason"] == "NO_MATCH"

    drv_dup = client.get(
        "/api/v1/internal/wa/driver-trips?phone=919822233344",
        headers={"X-WA-Service-Token": _make_service_token(user_id=2), "X-Tenant-ID": "demo123456", "X-TMS-User-ID": "2"},
    )
    assert drv_dup.json()["matched"] is False
    assert drv_dup.json()["reason"] == "DUPLICATE_PHONE"

    # 4. Web login handoff mints short-lived JWT carrying wa_link_token and enforces callback allowlist
    ho = client.post(
        "/api/v1/internal/wa/link-handoff",
        json={
            "wa_link_token": "tok_abc123",
            "wa_callback": "https://parthai-api.panthertms.com/link/tok_abc123",
        },
    )
    assert ho.status_code == 200
    decoded = jwt.decode(ho.json()["handoff_token"], WA_SECRET, algorithms=["HS256"])
    assert decoded["iss"] == "panther-tms-login"
    assert decoded["type"] == "wa_login_handoff"
    assert decoded["wa_link_token"] == "tok_abc123"
    assert decoded["tenant_id"] == "demo123456"
    assert decoded["user_id"] == 1
    assert "exp" in decoded

    ho_bad_local = client.post(
        "/api/v1/internal/wa/link-handoff",
        json={
            "wa_link_token": "tok_abc123",
            "wa_callback": "http://localhost:8081/link/tok_abc123",
        },
    )
    assert ho_bad_local.status_code == 403

    ho_bad_evil = client.post(
        "/api/v1/internal/wa/link-handoff",
        json={
            "wa_link_token": "tok_abc123",
            "wa_callback": "https://parthai-api.panthertms.com/evil/tok_abc123",
        },
    )
    assert ho_bad_evil.status_code == 403

    # 5. Tenant directory listing requires list_tenants scope and returns tenant metadata only
    t_forbid = client.get(
        "/api/v1/internal/wa/context/tenants",
        headers={"X-WA-Service-Token": _make_service_token(tenant_id="")},
    )
    assert t_forbid.status_code == 403

    t_ok = client.get(
        "/api/v1/internal/wa/context/tenants",
        headers={"X-WA-Service-Token": _make_service_token(tenant_id="", scope="list_tenants")},
    )
    assert t_ok.status_code == 200
    tenants = t_ok.json()["tenants"]
    assert len(tenants) == 1
    assert tenants[0]["tenant_id"] == "demo123456"
    assert tenants[0]["company_code"] == "DEMOLOGISTICS"
    assert tenants[0]["company_name"] == "Demo Logistics Pvt Ltd"

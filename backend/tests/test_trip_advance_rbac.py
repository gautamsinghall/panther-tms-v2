from types import SimpleNamespace
import pytest

from app.auth.dependencies import _matches_permission, require_any_permission
from app.core.errors import ForbiddenException


@pytest.mark.asyncio
async def test_fleet_user_allowed_lookup_permissions():
    fleet_role = SimpleNamespace(
        permissions=[
            SimpleNamespace(module="fleet", feature="trip_advance", permission="view", is_allowed=True),
            SimpleNamespace(module="fleet", feature="trip_advance", permission="create", is_allowed=True),
        ]
    )
    fleet_user = SimpleNamespace(id=7, role="EMPLOYEE", is_superuser=False, custom_role=fleet_role, office_assignments=[])
    tenant = SimpleNamespace(status="ACTIVE", company_code="TEST")
    office = SimpleNamespace(id=1)

    # 1. Wildcard fleet check matches trip_advance view/create
    assert _matches_permission("fleet", "general", "view", "fleet", "trip_advance", "view", True)
    assert _matches_permission("fleet", "*", "create", "fleet", "trip_advance", "create", True)

    # 2. Fleet user can read lookup endpoints via require_any_permission
    dep = require_any_permission(("misc", "account", "view"), ("accounts", "*", "view"), ("fleet", "*", "view"))
    assert await dep(user=fleet_user, tenant=tenant, current_office=office) is fleet_user

    # 3. Unrelated user without fleet/misc/accounts permission is still rejected
    empty_user = SimpleNamespace(id=8, role="EMPLOYEE", is_superuser=False, custom_role=SimpleNamespace(permissions=[]), office_assignments=[])
    with pytest.raises(ForbiddenException):
        await dep(user=empty_user, tenant=tenant, current_office=office)

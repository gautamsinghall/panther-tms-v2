from __future__ import annotations
import enum
from typing import Optional
from datetime import datetime, timezone, date
from sqlalchemy import Boolean, Column, DateTime, Date, ForeignKey, Integer, BigInteger, LargeBinary, Numeric, String, Text, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
from app.tenant_db.base import TenantBase

class User(TenantBase):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="EMPLOYEE", nullable=False)  # COMPANY_ADMIN, EMPLOYEE
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    custom_role = relationship("Role", back_populates="users", lazy="selectin")
    office_assignments = relationship("UserOfficeAssignment", back_populates="user", cascade="all, delete-orphan", lazy="selectin")


class UserOfficeAssignment(TenantBase):
    """
    Junction mapping users to authorized issuing offices / branches.
    Enforces multi-office authorization, default office context, and optional office-specific roles.
    """
    __tablename__ = "user_office_assignments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    office_id = Column(Integer, ForeignKey("profile_branches.id", ondelete="CASCADE"), nullable=False, index=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="SET NULL"), nullable=True)
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user = relationship("User", back_populates="office_assignments")
    office = relationship("Branch", lazy="selectin")
    role = relationship("Role", lazy="selectin")


class Role(TenantBase):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_system = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    users = relationship("User", back_populates="custom_role")
    permissions = relationship("RolePermission", back_populates="role", cascade="all, delete-orphan", lazy="selectin")


class RolePermission(TenantBase):
    __tablename__ = "role_permissions"

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False, index=True)
    module = Column(String(100), nullable=False, index=True)  # e.g., 'general', 'settings', 'transport'
    feature = Column(String(100), nullable=False, index=True)  # e.g., 'consignee', 'consigner', 'users'
    permission = Column(String(50), nullable=False)  # 'view', 'create', 'edit', 'delete', 'approve'
    is_allowed = Column(Boolean, default=True, nullable=False)

    role = relationship("Role", back_populates="permissions")


class CompanySetting(TenantBase):
    __tablename__ = "company_settings"
    __table_args__ = (UniqueConstraint("issuing_office_id", name="uq_company_settings_office"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    gstin = Column(String(15), nullable=True)
    pan = Column(String(10), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    bank_name = Column(String(150), nullable=True)
    bank_account_no = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    bank_branch = Column(String(150), nullable=True)
    website = Column(String(255), nullable=True)
    logo_url = Column(Text, nullable=True)
    signature_url = Column(Text, nullable=True)
    signing_authority_name = Column(String(255), nullable=True)
    signing_authority_designation = Column(String(255), nullable=True)
    issuing_office = Column(String(255), nullable=True)
    default_issuing_office_id = Column(Integer, nullable=True)
    nature_transport = Column(Boolean, default=True, nullable=False)
    nature_packing = Column(Boolean, default=False, nullable=False)
    nature_warehouse = Column(Boolean, default=False, nullable=False)

    # API Center, E-Way Bill, GST & PAN Integration
    ewb_username = Column(String(100), nullable=True)
    ewb_password = Column(String(255), nullable=True)
    ewb_gstin = Column(String(20), nullable=True)
    is_ewb_active = Column(Boolean, default=True, nullable=False)
    is_gst_active = Column(Boolean, default=True, nullable=False)
    is_pan_active = Column(Boolean, default=True, nullable=False)
    is_rc_active = Column(Boolean, default=True, nullable=False)
    is_dl_active = Column(Boolean, default=True, nullable=False)
    gsp_client_id_override = Column(String(255), nullable=True)
    gsp_client_secret_override = Column(String(255), nullable=True)
    gsp_base_url_override = Column(String(255), nullable=True)
    rc_api_key_override = Column(String(255), nullable=True)
    dl_api_key_override = Column(String(255), nullable=True)
    rc_api_url_override = Column(String(255), nullable=True)
    dl_api_url_override = Column(String(255), nullable=True)

    # Freight Tiger SIM Tracking Integration (PRD §11 / FT Trip APIs)
    ft_base_url = Column(String(255), default="https://api.freighttiger.com/api/tether", nullable=True)
    ft_auth_token = Column(Text, nullable=True)
    is_ft_active = Column(Boolean, default=True, nullable=False)

    # WheelsEye GPS Tracking Integration
    wheelseye_api_token = Column(String(255), nullable=True)
    wheelseye_base_url = Column(String(255), default="https://api.wheelseye.com", nullable=True)
    is_wheelseye_active = Column(Boolean, default=True, nullable=False)

    # FASTag Telemetry Rate Limit Cooldown (in minutes, default 10 min)
    fastag_cooldown_minutes = Column(Integer, default=10, nullable=False)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    @property
    def legal_name(self) -> Optional[str]:
        return self.company_name

    @property
    def trade_name(self) -> Optional[str]:
        return self.company_name



# ==============================================================================
# General Module Master Models (PRD §7.2)
# ==============================================================================

class BillingClient(TenantBase):
    """Corporate client / bill-to commercial party master"""
    __tablename__ = "general_billing_clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    code = Column(String(50), nullable=True, index=True)
    company_name = Column(String(255), nullable=True)
    contact_person = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    gstin = Column(String(15), nullable=True, index=True)
    pan = Column(String(10), nullable=True, index=True)
    tds_rate = Column(Numeric(5, 2), default=0.00, nullable=True)
    incorporation_date = Column(Date, nullable=True)
    billing_state = Column(String(100), nullable=True)
    credit_period_days = Column(Integer, default=30, nullable=True)
    credit_limit = Column(Numeric(12, 2), default=0.00, nullable=True)
    payment_terms = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    country = Column(String(100), default="India", nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    # Group Company assignment (nullable – unassigned clients have NULL)
    group_company_id = Column(Integer, ForeignKey("general_group_companies.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id])
    group_company = relationship("GroupCompany", foreign_keys=[group_company_id], back_populates="billing_clients")


class Consignee(TenantBase):
    """Receiving party / Delivery destination master"""
    __tablename__ = "general_consignees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    code = Column(String(50), nullable=True, index=True)
    contact_person = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    gstin = Column(String(15), nullable=True)
    pan = Column(String(10), nullable=True)
    address = Column(Text, nullable=True)
    location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True, index=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    country = Column(String(100), default="India", nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id])
    location = relationship("Location", foreign_keys=[location_id])

    @property
    def location_name(self) -> Optional[str]:
        if self.location:
            return self.location.name
        if self.city and self.state:
            return f"{self.city}, {self.state}"
        return self.city or None

    @property
    def location_display(self) -> Optional[str]:
        if self.location:
            parts = [self.location.city_name, self.location.state, self.location.pincode]
            return ", ".join(p for p in parts if p) or None
        parts = [self.city, self.state, self.pincode]
        return ", ".join(p for p in parts if p) or None


class Consigner(TenantBase):
    """Dispatching party / Shipper master"""
    __tablename__ = "general_consigners"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    code = Column(String(50), nullable=True, index=True)
    contact_person = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    gstin = Column(String(15), nullable=True)
    pan = Column(String(10), nullable=True)
    address = Column(Text, nullable=True)
    location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True, index=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    country = Column(String(100), default="India", nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id])
    location = relationship("Location", foreign_keys=[location_id])

    @property
    def location_name(self) -> Optional[str]:
        if self.location:
            return self.location.name
        if self.city and self.state:
            return f"{self.city}, {self.state}"
        return self.city or None

    @property
    def location_display(self) -> Optional[str]:
        if self.location:
            parts = [self.location.city_name, self.location.state, self.location.pincode]
            return ", ".join(p for p in parts if p) or None
        parts = [self.city, self.state, self.pincode]
        return ", ".join(p for p in parts if p) or None


class Location(TenantBase):
    """Country / State / City Location with Pickup & Drop flags (PRD §7.2)"""
    __tablename__ = "general_locations"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String(100), default="India", nullable=False)
    state = Column(String(100), nullable=False, index=True)
    city_name = Column(String(100), nullable=False, index=True)
    location_code = Column(String(50), nullable=True, index=True)
    is_pickup_point = Column(Boolean, default=True, nullable=False)
    is_drop_point = Column(Boolean, default=True, nullable=False)
    address = Column(Text, nullable=True)
    pincode = Column(String(20), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id])

    @property
    def name(self) -> str:
        """Display / reference name (City, State)"""
        if self.city_name and self.state:
            return f"{self.city_name}, {self.state}"
        return self.city_name or self.state or self.location_code or "Unknown"


class Industry(TenantBase):
    """Industry vertical master (e.g. Steel, Cement, FMCG, Auto)"""
    __tablename__ = "general_industries"
    __table_args__ = (UniqueConstraint("issuing_office_id", "name", name="uq_general_industries_office_name"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=False, nullable=False, index=True)
    code = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class GroupCompany(TenantBase):
    """Sister/group companies sharing this tenant subscription (PRD §6 & §7.2)"""
    __tablename__ = "general_group_companies"
    __table_args__ = (UniqueConstraint("issuing_office_id", "company_name", name="uq_general_group_companies_office_name"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), unique=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    billing_clients = relationship("BillingClient", back_populates="group_company", lazy="selectin")

    @property
    def name(self) -> str:
        return self.company_name


class Unit(TenantBase):
    """Unit of measurement (e.g. MT, Tonne, KG, Box, CBM)"""
    __tablename__ = "general_units"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "name", name="uq_general_units_office_name"),
        UniqueConstraint("issuing_office_id", "code", name="uq_general_units_office_code"),
    )
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=False, nullable=False, index=True)
    code = Column(String(20), unique=False, nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class MethodOfPacking(TenantBase):
    """Method of packing (e.g. Wooden Pallets, Corrugated Boxes, Gunny Bags, Loose)"""
    __tablename__ = "general_packing_methods"
    __table_args__ = (UniqueConstraint("issuing_office_id", "name", name="uq_general_packing_methods_office_name"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=False, nullable=False, index=True)
    code = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class LoadType(TenantBase):
    """Load Type master (e.g. Full Truck Load, Part Truck Load, Container, ODC, Parcel)"""
    __tablename__ = "general_load_types"
    __table_args__ = (UniqueConstraint("issuing_office_id", "name", name="uq_general_load_types_office_name"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=False, nullable=False, index=True)
    code = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class VehicleType(TenantBase):
    """Vehicle / Truck Type master (e.g. 32 FT MXL, 20 FT, 22 FT)"""
    __tablename__ = "general_vehicle_types"
    __table_args__ = (UniqueConstraint("issuing_office_id", "name", name="uq_general_vehicle_types_office_name"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=False, nullable=False, index=True)
    code = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class Vendor(TenantBase):
    """Vendor / Supplier / Transporter master"""
    __tablename__ = "general_vendors"

    id = Column(Integer, primary_key=True, index=True)
    # General Details
    name = Column(String(255), nullable=False, index=True)
    incorporation_date = Column(Date, nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)

    # GST Details
    pan = Column(String(10), nullable=True, index=True)
    pan_state = Column(String(100), nullable=True)
    tan_no = Column(String(20), nullable=True)
    gstin = Column(String(15), nullable=True, index=True)
    billing_state = Column(String(100), nullable=True)
    gst_exempt = Column(String(50), default="No", nullable=True)
    tds_declaration = Column(String(100), nullable=True)

    # Primary Address
    address_type = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    country = Column(String(100), default="India", nullable=True)
    state = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)

    # Secondary Address
    secondary_address_type = Column(String(100), nullable=True)
    secondary_address = Column(Text, nullable=True)
    secondary_country = Column(String(100), default="India", nullable=True)
    secondary_state = Column(String(100), nullable=True)
    secondary_city = Column(String(100), nullable=True)
    secondary_pincode = Column(String(20), nullable=True)

    # Additional / Legal Details
    fax = Column(String(50), nullable=True)
    website = Column(String(255), nullable=True)
    industry = Column(String(100), nullable=True)
    legal_status = Column(String(100), nullable=True)
    group_company = Column(String(150), nullable=True)
    account_status = Column(String(50), default="Active", nullable=True)
    route_lanes = Column(JSON, default=list, nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id])



# ==============================================================================
# Phase 2: Transport Module Enums & Entities (PRD §7.3, §7.4 & Architecture §9)
# ==============================================================================

class JobStatus(str, enum.Enum):
    OPEN = "OPEN"
    BOOKED = "BOOKED"
    DISPATCHED = "DISPATCHED"
    DELIVERED = "DELIVERED"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"


class LRStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    BOOKED = "BOOKED"
    LOADED = "LOADED"
    IN_TRANSIT = "IN_TRANSIT"
    ARRIVED = "ARRIVED"
    DELIVERED = "DELIVERED"
    POD_RECEIVED = "POD_RECEIVED"
    POD_VERIFIED = "POD_VERIFIED"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"


class HireChallanStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    CONFIRMED = "CONFIRMED"
    ISSUED = "ISSUED"
    TRANSIT = "TRANSIT"
    SETTLED = "SETTLED"
    CANCELLED = "CANCELLED"


class OwnTruckChallanStatus(str, enum.Enum):
    ISSUED = "ISSUED"
    IN_TRANSIT = "IN_TRANSIT"
    COMPLETED = "COMPLETED"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"


class PODCondition(str, enum.Enum):
    OK = "OK"
    DAMAGED = "DAMAGED"
    SHORTAGE = "SHORTAGE"


class PODVerificationStatus(str, enum.Enum):
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"


class TrackingMode(str, enum.Enum):
    FASTAG = "FASTAG"
    GPS = "GPS"
    SIM = "SIM"


class SIMConsentStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class VehicleOwner(TenantBase):
    """Vehicle Owner master for market / hired vehicles"""
    __tablename__ = "transport_vehicle_owners"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    phone = Column(String(20), nullable=False, index=True)
    email = Column(String(100), nullable=True)
    pan = Column(String(10), nullable=True, index=True)
    aadhaar = Column(String(12), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    bank_name = Column(String(100), nullable=True)
    bank_account_no = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    route_lanes = Column(JSON, default=list, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    market_vehicles = relationship("MarketVehicle", back_populates="owner", lazy="selectin")


class Driver(TenantBase):
    """Driver master managing operational fleet operators"""
    __tablename__ = "transport_drivers"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    phone = Column(String(20), nullable=False, index=True)
    license_number = Column(String(50), unique=False, nullable=True, index=True)
    license_expiry = Column(Date, nullable=True)
    dl_status = Column(String(50), nullable=True)
    vehicle_classes = Column(String(255), nullable=True)
    valid_from = Column(Date, nullable=True)
    valid_upto = Column(Date, nullable=True)
    aadhar_no = Column(String(50), nullable=True)
    pan_no = Column(String(50), nullable=True)
    license_doc = Column(Text, nullable=True)
    aadhar_doc = Column(Text, nullable=True)
    pan_doc = Column(Text, nullable=True)
    badge_number = Column(String(50), nullable=True)
    current_address = Column(Text, nullable=True)
    emergency_contact = Column(String(50), nullable=True)
    blood_group = Column(String(10), nullable=True)
    dob = Column(Date, nullable=True)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class MarketVehicle(TenantBase):
    """Hired / Market Vehicle master"""
    __tablename__ = "transport_market_vehicles"
    __table_args__ = (UniqueConstraint("issuing_office_id", "vehicle_number", name="uq_transport_market_vehicles_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), unique=False, nullable=False, index=True)
    vehicle_type = Column(String(50), nullable=False)
    capacity_mt = Column(Numeric(10, 3), nullable=False, default=0)
    owner_id = Column(Integer, ForeignKey("transport_vehicle_owners.id"), nullable=True)
    owner_name = Column(String(150), nullable=True)
    owner_phone = Column(String(20), nullable=True)
    insurance_expiry = Column(Date, nullable=True)
    fitness_expiry = Column(Date, nullable=True)
    puc_expiry = Column(Date, nullable=True)

    # Step 1: Vehicle and Owner Details
    ownership_type = Column(String(50), default="Market Vehicle", nullable=True)

    # Step 2: Vehicle Specifications and Registration Details
    vehicle_description = Column(String(255), nullable=True)
    registration_date = Column(Date, nullable=True)
    vehicle_class = Column(String(100), nullable=True)
    engine_number = Column(String(100), nullable=True)
    chassis_number = Column(String(100), nullable=True)
    financier = Column(String(150), nullable=True)
    gvw_kg = Column(Numeric(10, 2), nullable=True)
    unladen_weight_kg = Column(Numeric(10, 2), nullable=True)
    emission_norms = Column(String(50), nullable=True)
    color = Column(String(50), nullable=True)
    cylinders = Column(Integer, nullable=True)
    seating_capacity = Column(Integer, nullable=True)
    rc_status = Column(String(50), default="ACTIVE", nullable=True)

    # Step 3: Validity Details
    tax_validity = Column(Date, nullable=True)
    permit_validity = Column(Date, nullable=True)

    # STEP 4: Equipment & Maintenance
    has_jack = Column(Boolean, default=False, nullable=True)
    has_raad = Column(Boolean, default=False, nullable=True)
    has_pana = Column(Boolean, default=False, nullable=True)
    has_stepney = Column(Boolean, default=False, nullable=True)
    has_tarpaulin_rassi = Column(Boolean, default=False, nullable=True)

    last_service_km = Column(Integer, nullable=True)
    last_service_done_at = Column(String(150), nullable=True)
    last_service_status = Column(String(50), nullable=True)
    driver_at_last_service = Column(String(150), nullable=True)
    driver_phone_at_last_service = Column(String(20), nullable=True)
    tyre_numbers = Column(String(100), nullable=True)

    rc_original_status = Column(String(100), nullable=True)
    rc_copy_doc = Column(Text, nullable=True)
    last_repair_bill_doc = Column(Text, nullable=True)
    is_verified = Column(Boolean, default=False, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    owner = relationship("VehicleOwner", back_populates="market_vehicles", lazy="selectin")


class CompanyVehicle(TenantBase):
    """Company-owned Fleet Vehicle master"""
    __tablename__ = "transport_company_vehicles"
    __table_args__ = (UniqueConstraint("issuing_office_id", "vehicle_number", name="uq_transport_company_vehicles_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), unique=False, nullable=False, index=True)
    vehicle_type = Column(String(50), nullable=False)
    capacity_mt = Column(Numeric(10, 3), nullable=False, default=0)
    owner_id = Column(Integer, ForeignKey("transport_vehicle_owners.id"), nullable=True)
    owner_name = Column(String(150), nullable=True)
    owner_phone = Column(String(20), nullable=True)
    chassis_number = Column(String(100), nullable=True)
    engine_number = Column(String(100), nullable=True)
    registration_date = Column(Date, nullable=True)
    insurance_expiry = Column(Date, nullable=True)
    fitness_expiry = Column(Date, nullable=True)
    puc_expiry = Column(Date, nullable=True)
    national_permit_expiry = Column(Date, nullable=True)

    # Step 1: Vehicle and Owner Details
    ownership_type = Column(String(50), default="Company Vehicle", nullable=True)

    # Step 2: Vehicle Specifications and Registration Details
    vehicle_description = Column(String(255), nullable=True)
    vehicle_class = Column(String(100), nullable=True)
    financier = Column(String(150), nullable=True)
    gvw_kg = Column(Numeric(10, 2), nullable=True)
    unladen_weight_kg = Column(Numeric(10, 2), nullable=True)
    emission_norms = Column(String(50), nullable=True)
    color = Column(String(50), nullable=True)
    cylinders = Column(Integer, nullable=True)
    seating_capacity = Column(Integer, nullable=True)
    rc_status = Column(String(50), default="ACTIVE", nullable=True)

    # Step 3: Validity Details
    tax_validity = Column(Date, nullable=True)
    permit_validity = Column(Date, nullable=True)

    # STEP 4: Equipment & Maintenance
    has_jack = Column(Boolean, default=False, nullable=True)
    has_raad = Column(Boolean, default=False, nullable=True)
    has_pana = Column(Boolean, default=False, nullable=True)
    has_stepney = Column(Boolean, default=False, nullable=True)
    has_tarpaulin_rassi = Column(Boolean, default=False, nullable=True)

    last_service_km = Column(Integer, nullable=True)
    last_service_done_at = Column(String(150), nullable=True)
    last_service_status = Column(String(50), nullable=True)
    driver_at_last_service = Column(String(150), nullable=True)
    driver_phone_at_last_service = Column(String(20), nullable=True)
    tyre_numbers = Column(String(100), nullable=True)

    rc_original_status = Column(String(100), nullable=True)
    rc_copy_doc = Column(Text, nullable=True)
    last_repair_bill_doc = Column(Text, nullable=True)

    default_driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True, index=True)
    current_odometer_km = Column(Integer, default=0, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    owner = relationship("VehicleOwner", lazy="selectin")
    default_driver = relationship("Driver", lazy="selectin")
    account = relationship("Account", foreign_keys=[account_id], lazy="selectin")


class Job(TenantBase):
    """Transport & Packing Job Order (PRD §7.3)"""
    __tablename__ = "transport_jobs"
    __table_args__ = (UniqueConstraint("issuing_office_id", "job_number", name="uq_transport_jobs_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(String(20), default="TRANSPORT", nullable=False, index=True)
    job_number = Column(String(50), unique=False, nullable=False, index=True)
    job_date = Column(Date, default=date.today, nullable=False)
    consigner_id = Column(Integer, ForeignKey("general_consigners.id"), nullable=True)
    consignee_id = Column(Integer, ForeignKey("general_consignees.id"), nullable=True)
    origin_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    destination_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    billing_client_id = Column(Integer, ForeignKey("general_billing_clients.id"), nullable=True)
    billing_party = Column(String(255), nullable=True)
    expected_dispatch_date = Column(Date, nullable=True)
    cargo_description = Column(Text, nullable=True)
    estimated_weight_mt = Column(Numeric(10, 3), default=0, nullable=True)
    estimated_packages = Column(Integer, default=0, nullable=True)
    # Packing Job fields (unused for TRANSPORT jobs)
    packing_pcs = Column(Integer, nullable=True)
    expected_pallets = Column(Integer, nullable=True)
    module_product = Column(String(255), nullable=True)
    module_dimensions = Column(String(120), nullable=True)
    pallet_dimensions = Column(String(120), nullable=True)
    packing_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    packing_address = Column(Text, nullable=True)
    packing_contact_person = Column(String(150), nullable=True)
    packing_mobile = Column(String(30), nullable=True)
    pickup_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    pickup_address = Column(Text, nullable=True)
    pickup_contact_person = Column(String(150), nullable=True)
    pickup_mobile = Column(String(30), nullable=True)
    vehicle_type = Column(String(100), nullable=True)

    status = Column(String(50), default=JobStatus.OPEN.value, nullable=False, index=True)
    special_instructions = Column(Text, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    consigner = relationship("Consigner", lazy="selectin")
    consignee = relationship("Consignee", lazy="selectin")
    origin_location = relationship("Location", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("Location", foreign_keys=[destination_location_id], lazy="selectin")
    packing_location = relationship("Location", foreign_keys=[packing_location_id], lazy="selectin")
    pickup_location = relationship("Location", foreign_keys=[pickup_location_id], lazy="selectin")
    billing_client = relationship("BillingClient", foreign_keys=[billing_client_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    lrs = relationship("LR", back_populates="job", lazy="selectin")

    @property
    def converted_lr(self):
        return self.lrs[0] if (hasattr(self, "lrs") and self.lrs) else None

    @property
    def lr_number(self):
        return self.converted_lr.lr_number if self.converted_lr else None

    @property
    def vehicle_number(self):
        return self.converted_lr.vehicle_number if self.converted_lr else None


class LR(TenantBase):
    """Lorry Receipt / Goods Receipt (LR/GR) - Core consignment document"""
    __tablename__ = "transport_lrs"
    __table_args__ = (UniqueConstraint("issuing_office_id", "lr_number", name="uq_transport_lrs_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    lr_number = Column(String(50), unique=False, nullable=False, index=True)
    lr_date = Column(Date, default=date.today, nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("transport_jobs.id"), nullable=True, index=True)
    consigner_id = Column(Integer, ForeignKey("general_consigners.id"), nullable=True, index=True)
    consignee_id = Column(Integer, ForeignKey("general_consignees.id"), nullable=True, index=True)
    origin_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    destination_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    vehicle_source = Column(String(20), default="MARKET", nullable=False)  # COMPANY or MARKET
    vehicle_number = Column(String(20), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    market_vehicle_id = Column(Integer, ForeignKey("transport_market_vehicles.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_phone = Column(String(20), nullable=True)
    financial_year = Column(String(20), nullable=True, index=True)
    is_closed = Column(Boolean, default=False, nullable=False, index=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    eway_bill_number = Column(String(50), nullable=True, index=True)
    unit_id = Column(Integer, ForeignKey("general_units.id"), nullable=True)
    packing_method_id = Column(Integer, ForeignKey("general_packing_methods.id"), nullable=True)
    package_count = Column(Integer, default=0, nullable=False)
    actual_weight_mt = Column(Numeric(10, 3), default=0, nullable=False)
    chargeable_weight_mt = Column(Numeric(10, 3), default=0, nullable=False)
    
    # Financial fields - MUST be fixed-point Numeric(12, 2) per rules.md §7
    freight_rate = Column(Numeric(12, 2), default=0, nullable=False)
    freight_amount = Column(Numeric(12, 2), default=0, nullable=False)
    loading_charges = Column(Numeric(12, 2), default=0, nullable=False)
    unloading_charges = Column(Numeric(12, 2), default=0, nullable=False)
    other_charges = Column(Numeric(12, 2), default=0, nullable=False)
    total_freight_amount = Column(Numeric(12, 2), default=0, nullable=False)
    advance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    balance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    
    status = Column(String(50), default=LRStatus.DRAFT.value, nullable=False, index=True)
    shipment_status = Column(String(50), default="Pending", nullable=True)
    shipment_status_history = Column(JSON, default=list, nullable=True)
    remarks = Column(Text, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Issuing Office Scoping (Minimal reference - full office details loaded from master)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    # 36-Field Standard LR Specification
    booking_status = Column(String(50), default="Booked", nullable=True)
    dispatch_date = Column(Date, default=date.today, nullable=True)
    appointment_date = Column(Date, nullable=True)
    billing_customer_id = Column(Integer, ForeignKey("general_billing_clients.id"), nullable=True, index=True)
    via = Column(String(255), nullable=True)
    vehicle_type = Column(String(100), nullable=True)
    eway_bill_date = Column(Date, nullable=True)
    eway_bill_expiry = Column(Date, nullable=True)
    invoice_no = Column(String(100), nullable=True)
    invoice_date = Column(Date, nullable=True)
    invoice_value = Column(Numeric(14, 2), default=0.00, nullable=True)
    cha_job_number = Column(String(100), nullable=True)
    bill_of_entry = Column(String(100), nullable=True)
    container_no = Column(String(100), nullable=True)
    seal_no = Column(String(100), nullable=True)
    load_type_id = Column(Integer, ForeignKey("general_load_types.id"), nullable=True)
    load_type = Column(String(100), nullable=True)
    lr_type = Column(String(20), default="TRANSPORT", nullable=False, index=True)
    space_sqft = Column(Numeric(12, 2), nullable=True)
    payment_type = Column(String(50), default="To Be Billed", nullable=True)
    show_amounts_in_print = Column(Boolean, default=False, nullable=False)
    eta = Column(String(100), nullable=True)
    particulars = Column(Text, nullable=True)
    lr_series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    invoice_items = Column(JSON, default=list, nullable=True)
    is_billed = Column(Boolean, default=False, nullable=False, index=True)

    job = relationship("Job", back_populates="lrs", lazy="selectin")
    consigner = relationship("Consigner", foreign_keys=[consigner_id], lazy="selectin")
    consignee = relationship("Consignee", foreign_keys=[consignee_id], lazy="selectin")
    origin_location = relationship("Location", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("Location", foreign_keys=[destination_location_id], lazy="selectin")
    unit = relationship("Unit", lazy="selectin")
    packing_method = relationship("MethodOfPacking", lazy="selectin")
    hire_challan = relationship("HireChallan", back_populates="lr", uselist=False, lazy="selectin")
    own_truck_challan = relationship("OwnTruckChallan", back_populates="lr", uselist=False, lazy="selectin")
    pod_record = relationship("PODRecord", back_populates="lr", uselist=False, lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    billing_customer = relationship("BillingClient", foreign_keys=[billing_customer_id], lazy="selectin")
    load_type_rel = relationship("LoadType", foreign_keys=[load_type_id], lazy="selectin")
    lr_series = relationship("SeriesMaster", foreign_keys=[lr_series_id], lazy="selectin")
    sim_trips = relationship("SIMTripRecord", back_populates="lr", lazy="selectin")
    fastag_trips = relationship("FastagTripRecord", back_populates="lr", lazy="selectin")


class HireChallan(TenantBase):
    """Hire Challan for market/hired vehicles (PRD §7.3)"""
    __tablename__ = "transport_hire_challans"
    __table_args__ = (UniqueConstraint("issuing_office_id", "challan_number", name="uq_transport_hcs_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    challan_number = Column(String(50), unique=False, nullable=False, index=True)
    challan_date = Column(Date, default=date.today, nullable=False, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    market_vehicle_id = Column(Integer, ForeignKey("transport_market_vehicles.id"), nullable=True)
    owner_id = Column(Integer, ForeignKey("transport_vehicle_owners.id"), nullable=True)
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_phone = Column(String(20), nullable=True)
    from_location = Column(String(150), nullable=True)
    to_location = Column(String(150), nullable=True)
    
    # Financial fields - MUST be fixed-point Numeric(12, 2) per rules.md §7
    hire_rate = Column(Numeric(12, 2), default=0, nullable=False)
    advance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    balance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    tds_rate = Column(Numeric(5, 2), default=0, nullable=False)
    tds_amount = Column(Numeric(12, 2), default=0, nullable=False)
    detention_charge = Column(Numeric(12, 2), default=0, nullable=False)
    mamul_charges = Column(Numeric(12, 2), default=0, nullable=False)
    net_payable_amount = Column(Numeric(12, 2), default=0, nullable=False)
    
    status = Column(String(50), default=HireChallanStatus.DRAFT.value, nullable=False, index=True)
    remarks = Column(Text, nullable=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    hc_series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    vendor_ref_no = Column(String(100), nullable=True)
    tds_category = Column(String(100), nullable=True)
    loading_expenses = Column(JSON, default=list, nullable=True)
    unloading_expenses = Column(JSON, default=list, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_by_user_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", back_populates="hire_challan", lazy="selectin")
    owner = relationship("VehicleOwner", lazy="selectin")
    vendor = relationship("Vendor", lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    hc_series = relationship("SeriesMaster", foreign_keys=[hc_series_id], lazy="selectin")


class OwnTruckChallan(TenantBase):
    """Own Truck Challan (OTC) for Company-Owned Vehicles with non-accounting market rate benchmark."""
    __tablename__ = "transport_own_truck_challans"
    __table_args__ = (UniqueConstraint("issuing_office_id", "otc_number", name="uq_transport_otcs_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    otc_number = Column(String(50), unique=False, nullable=False, index=True)
    otc_date = Column(Date, default=date.today, nullable=False, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)

    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    job_id = Column(Integer, ForeignKey("transport_jobs.id"), nullable=True, index=True)
    trip_number = Column(String(100), nullable=True, index=True)

    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=False, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=False, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_phone = Column(String(20), nullable=True)

    from_location = Column(String(150), nullable=True)
    to_location = Column(String(150), nullable=True)
    opening_odometer_km = Column(Integer, nullable=True)
    closing_odometer_km = Column(Integer, nullable=True)
    total_km = Column(Integer, nullable=True)

    # Internal comparison benchmark ONLY — never creates a vendor payable or expense entry
    market_hire_benchmark = Column(Numeric(12, 2), default=0, nullable=False)
    benchmark_notes = Column(Text, nullable=True)

    status = Column(String(50), default=OwnTruckChallanStatus.ISSUED.value, nullable=False, index=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    closed_by_user_id = Column(Integer, nullable=True)
    closure_remarks = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_by_user_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    lr = relationship("LR", back_populates="own_truck_challan", lazy="selectin")
    job = relationship("Job", foreign_keys=[job_id], lazy="selectin")
    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    series = relationship("SeriesMaster", foreign_keys=[series_id], lazy="selectin")


class ArrivalReport(TenantBase):
    """Arrival & Unloading Inspection Report at destination hub (PRD §7.3)"""
    __tablename__ = "transport_arrival_reports"
    __table_args__ = (UniqueConstraint("issuing_office_id", "report_number", name="uq_transport_ar_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    report_number = Column(String(50), unique=False, nullable=False, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    arrival_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    delivered_date = Column(Date, default=date.today, nullable=False)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=False, index=True)
    hire_challan_id = Column(Integer, ForeignKey("transport_hire_challans.id"), nullable=True, index=True)
    job_id = Column(Integer, ForeignKey("transport_jobs.id"), nullable=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    created_by_user_id = Column(Integer, nullable=True)

    # Consignment Details (Auto-filled from LR & HC)
    customer_name = Column(String(255), nullable=True)
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    vendor_name = Column(String(255), nullable=True)
    delivered_time = Column(String(20), nullable=True)
    goods_condition = Column(String(50), default="CORRECT", nullable=False)
    debit_note_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    credit_note_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    from_location = Column(String(150), nullable=True)
    to_location = Column(String(150), nullable=True)
    lr_date = Column(Date, nullable=True)
    transit_days = Column(Integer, default=0, nullable=True)
    eta = Column(String(100), nullable=True)
    booked_packages = Column(Integer, default=0, nullable=False)
    booked_weight = Column(Numeric(12, 3), default=0.000, nullable=False)
    issued_by = Column(String(150), nullable=True)
    vehicle_number = Column(String(20), nullable=True, index=True)

    # Delivery Details
    delivered_packages = Column(Integer, default=0, nullable=False)
    delivered_weight = Column(Numeric(12, 3), default=0.000, nullable=False)
    shortage_packages = Column(Integer, default=0, nullable=False)
    shortage_weight = Column(Numeric(12, 3), default=0.000, nullable=False)
    damage_packages = Column(Integer, default=0, nullable=False)
    damage_remarks = Column(Text, nullable=True)

    # Deductions
    deduction_shortage = Column(Numeric(12, 2), default=0.00, nullable=False)
    deduction_others = Column(Numeric(12, 2), default=0.00, nullable=False)
    deduction_damage = Column(Numeric(12, 2), default=0.00, nullable=False)
    deduction_delay = Column(Numeric(12, 2), default=0.00, nullable=False)
    total_deductions = Column(Numeric(12, 2), default=0.00, nullable=False)

    # Additional Payable For
    payable_detention = Column(Numeric(12, 2), default=0.00, nullable=False)
    payable_mis_others = Column(Numeric(12, 2), default=0.00, nullable=False)
    payable_labour = Column(Numeric(12, 2), default=0.00, nullable=False)
    payable_border_expense = Column(Numeric(12, 2), default=0.00, nullable=False)
    total_additional_payable = Column(Numeric(12, 2), default=0.00, nullable=False)

    # Net / Condition
    net_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    condition_remarks = Column(Text, nullable=True)
    destination_hub = Column(String(150), nullable=True)
    unloaded_by = Column(String(100), nullable=True)
    receiver_name = Column(String(100), nullable=True)
    status = Column(String(50), default="COMPLETED", nullable=False)

    # Compatibility columns preserved in database
    packages_received = Column(Integer, default=0, nullable=True)
    packages_damaged = Column(Integer, default=0, nullable=True)
    packages_short = Column(Integer, default=0, nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", lazy="selectin")
    hire_challan = relationship("HireChallan", foreign_keys=[hire_challan_id], lazy="selectin")
    vendor = relationship("Vendor", foreign_keys=[vendor_id], lazy="selectin")
    debit_note_voucher = relationship("Voucher", foreign_keys=[debit_note_voucher_id], lazy="selectin")
    credit_note_voucher = relationship("Voucher", foreign_keys=[credit_note_voucher_id], lazy="selectin")
    series = relationship("SeriesMaster", foreign_keys=[series_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")


class PODRecord(TenantBase):
    """Proof of Delivery (POD) Records & Verification (PRD §7.3)"""
    __tablename__ = "transport_pod_records"
    __table_args__ = (UniqueConstraint("issuing_office_id", "pod_number", name="uq_transport_pod_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    pod_number = Column(String(50), unique=False, nullable=False, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), unique=True, nullable=False)
    delivery_date = Column(Date, default=date.today, nullable=False)
    receiver_name = Column(String(150), nullable=False)
    receiver_phone = Column(String(20), nullable=True)
    received_condition = Column(String(50), default=PODCondition.OK.value, nullable=False)
    packages_delivered = Column(Integer, default=0, nullable=False)
    document_path = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    verification_status = Column(String(50), default=PODVerificationStatus.PENDING.value, nullable=False, index=True)
    verified_by_user_id = Column(Integer, nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", back_populates="pod_record", lazy="selectin")


class LoadingSlip(TenantBase):
    """Loading Slip memorandum issued at vehicle loading & freight dispatch (PRD §7.3)"""
    __tablename__ = "transport_loading_slips"
    __table_args__ = (UniqueConstraint("issuing_office_id", "slip_number", name="uq_transport_ls_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    slip_number = Column(String(50), unique=False, nullable=False, index=True)
    slip_date = Column(Date, default=date.today, nullable=False)
    slip_series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    vehicle_number = Column(String(30), nullable=False)
    consigner_id = Column(Integer, ForeignKey("general_consigners.id"), nullable=True)
    consigner_name = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=False)
    email = Column(String(255), nullable=True)
    pan = Column(String(20), nullable=True)
    lorry_coordinator = Column(String(150), nullable=True)
    lorry_coordinator_phone = Column(String(50), nullable=True)
    origin_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    destination_location_id = Column(Integer, ForeignKey("general_locations.id"), nullable=True)
    loading_point = Column(String(150), nullable=True)
    unloading_point = Column(String(150), nullable=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True)
    loading_date = Column(Date, nullable=True)
    remark = Column(Text, nullable=True)
    total_freight = Column(Numeric(12, 2), default=0, nullable=False)
    advance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    advance_diesel_slip = Column(Numeric(12, 2), default=0, server_default="0.00", nullable=True)
    detention_charge = Column(Numeric(12, 2), default=0, nullable=False)
    commission_amount = Column(Numeric(12, 2), default=0, nullable=False)
    mamul_hammali = Column(Numeric(12, 2), default=0, nullable=False)
    total_amount = Column(Numeric(12, 2), default=0, nullable=False)
    hire_challan_id = Column(Integer, ForeignKey("transport_hire_challans.id"), nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    consigner = relationship("Consigner", foreign_keys=[consigner_id], lazy="selectin")
    origin_location = relationship("Location", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("Location", foreign_keys=[destination_location_id], lazy="selectin")
    lr = relationship("LR", foreign_keys=[lr_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    slip_series = relationship("SeriesMaster", foreign_keys=[slip_series_id], lazy="selectin")
    hire_challan = relationship("HireChallan", foreign_keys=[hire_challan_id], lazy="selectin")


# ==============================================================================
# Integration Gap Handlers per Rules.md §2 (Do-Not-Invent Principle)
# ==============================================================================

class EWayBill(TenantBase):
    """
    E-Way Bill manual entry record.
    INTEGRATION POINT: UNKNOWN / NEEDS VERIFICATION — NIC E-Way Bill API provider
    not yet confirmed per PRD §11. Manual entry implemented.
    """
    __tablename__ = "transport_eway_bills"
    __table_args__ = (UniqueConstraint("issuing_office_id", "eway_bill_number", name="uq_transport_ewb_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    eway_bill_number = Column(String(50), unique=False, nullable=False, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True)
    generated_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    valid_until = Column(DateTime(timezone=True), nullable=False)
    from_pincode = Column(String(10), nullable=True)
    to_pincode = Column(String(10), nullable=True)
    approx_distance_km = Column(Integer, default=0, nullable=False)
    vehicle_number = Column(String(20), nullable=True)
    status = Column(String(50), default="ACTIVE", nullable=False)  # ACTIVE, EXTENDED, CANCELLED
    is_manual_entry = Column(Boolean, default=True, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", lazy="selectin")


class TrackingPing(TenantBase):
    """
    Telemetry tracking records for FASTag / GPS / SIM tracking.
    INTEGRATION POINT: UNKNOWN / NEEDS VERIFICATION — FASTag (NPCI/NETC),
    GPS (WheelsEye/LocoNav/Trakmate), SIM (consent gateway) providers not yet
    confirmed per PRD §11. Telemetry shell & ping persistence implemented.
    """
    __tablename__ = "transport_tracking_pings"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    tracking_mode = Column(String(20), default=TrackingMode.GPS.value, nullable=False)  # FASTAG, GPS, SIM
    identifier = Column(String(100), nullable=False)  # Tag ID, Device IMEI, or Mobile Phone
    last_latitude = Column(Numeric(9, 6), nullable=True)
    last_longitude = Column(Numeric(9, 6), nullable=True)
    location_name = Column(String(255), nullable=True)
    speed_kmh = Column(Numeric(5, 2), default=0, nullable=True)
    last_ping_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class SIMTripRecord(TenantBase):
    """
    Freight Tiger SIM-Based Trip Tracking Record.
    Manages end-to-end SIM telecom consent, live location pings,
    ETA, distance remaining, and shareable live tracking URLs.
    Ref: https://freight-tiger.readme.io/reference and FT Trip APIs Documentation.
    """
    __tablename__ = "transport_sim_trips"
    __table_args__ = (UniqueConstraint("issuing_office_id", "feed_unique_id", name="uq_transport_sim_office_uid"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    feed_unique_id = Column(String(100), unique=False, nullable=False, index=True)
    ft_trip_id = Column(BigInteger, nullable=True, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_phone = Column(String(20), nullable=False, index=True)

    # Consent status: PENDING, ACCEPTED, REJECTED
    consent_status = Column(String(50), default=SIMConsentStatus.PENDING.value, nullable=False)
    is_consent_done = Column(Boolean, default=False, nullable=False)

    # Trip status: Open / Closed (status_code 1 / 0 per FT schema)
    status = Column(String(50), default="Open", nullable=False)
    status_code = Column(Integer, default=1, nullable=False)

    # Telemetry and navigation
    share_url = Column(Text, nullable=True)
    last_latitude = Column(Numeric(9, 6), nullable=True)
    last_longitude = Column(Numeric(9, 6), nullable=True)
    last_location_address = Column(Text, nullable=True)
    recorded_at = Column(DateTime(timezone=True), nullable=True)

    eta = Column(DateTime(timezone=True), nullable=True)
    eta_updated_at = Column(DateTime(timezone=True), nullable=True)
    distance_remaining_km = Column(Numeric(10, 2), nullable=True)
    total_distance_km = Column(Numeric(10, 2), nullable=True)

    origin_address = Column(Text, nullable=True)
    destination_address = Column(Text, nullable=True)
    route_code = Column(String(100), nullable=True)

    # Carrier & Operations Metadata
    operator_name = Column(String(50), nullable=True)  # Jio, Airtel, Vi, BSNL
    consignor_name = Column(String(200), nullable=True)
    consignee_name = Column(String(200), nullable=True)
    milestone = Column(String(100), default="In Transit", nullable=True)
    trip_direction = Column(String(50), default="Outbound", nullable=True)
    is_delayed = Column(Boolean, default=False, nullable=False)
    is_starred = Column(Boolean, default=False, nullable=False)
    ewb_number = Column(String(100), nullable=True)
    ewb_expiry = Column(DateTime(timezone=True), nullable=True)
    comments = Column(JSON, default=list, nullable=True)

    last_synced_at = Column(DateTime(timezone=True), nullable=True)
    last_billed_at = Column(DateTime(timezone=True), nullable=True)
    billing_cycles_charged = Column(Integer, default=1, nullable=False)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    close_comment = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", back_populates="sim_trips", lazy="selectin")


class FastagCooldown(TenantBase):
    """
    1-Hour API rate limit and cooldown per vehicle for FASTag Logitrack / NETC API.
    Prevents redundant third-party API queries.
    """
    __tablename__ = "transport_fastag_cooldown"
    __table_args__ = (UniqueConstraint("issuing_office_id", "vehicle_number", name="uq_transport_fastag_cd_office_veh"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), unique=False, nullable=False, index=True)
    last_sync = Column(DateTime(timezone=True), nullable=False)


class FastagTripRecord(TenantBase):
    """
    FASTag Trip Tracking Record (Manual or LR-Linked).
    Allows setting custom/manual Origin (From) and Destination (To) route waypoints
    even if the user does not want to create an LR, as well as linking to an existing LR.
    """
    __tablename__ = "transport_fastag_trips"
    __table_args__ = (UniqueConstraint("issuing_office_id", "trip_number", name="uq_transport_fastag_trips_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    trip_number = Column(String(50), unique=False, nullable=False, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    is_manual = Column(Boolean, default=True, nullable=False)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    lr_number = Column(String(50), nullable=True)
    origin_name = Column(String(255), nullable=False)
    destination_name = Column(String(255), nullable=False)
    intermediate_stops = Column(JSON, default=list, nullable=True)
    status = Column(String(50), default="ACTIVE", nullable=False)  # ACTIVE, COMPLETED, CANCELLED
    start_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=True)
    total_distance_km = Column(Numeric(10, 2), nullable=True)
    covered_distance_km = Column(Numeric(10, 2), nullable=True)
    remaining_distance_km = Column(Numeric(10, 2), nullable=True)
    toll_count = Column(Integer, default=0, nullable=False)
    last_toll_name = Column(String(255), nullable=True)
    last_toll_time = Column(DateTime(timezone=True), nullable=True)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", back_populates="fastag_trips", lazy="selectin")
    toll_logs = relationship("TollLog", back_populates="fastag_trip", lazy="selectin", cascade="all, delete-orphan")


class TollLog(TenantBase):
    """
    Toll plaza crossings and geocoded checkpoints detected via NETC / FASTag API.
    """
    __tablename__ = "transport_fastag_toll_logs"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    lr_no = Column(String(50), nullable=True, index=True)
    fastag_trip_id = Column(Integer, ForeignKey("transport_fastag_trips.id"), nullable=True, index=True)
    toll_plaza_name = Column(String(255), nullable=False)
    geocode = Column(String(100), nullable=True)  # e.g. "25.7711,73.3234"
    latitude = Column(Numeric(9, 6), nullable=True)
    longitude = Column(Numeric(9, 6), nullable=True)
    reader_read_time = Column(DateTime(timezone=True), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    fastag_trip = relationship("FastagTripRecord", back_populates="toll_logs", lazy="selectin")


class FastagWalletTransaction(TenantBase):
    """
    Stores tenant-specific audit ledger transactions for FASTag API telemetry wallet credits.
    Stored directly in the tenant's isolated database.
    Tariff is fixed at Rs. 1.50 per vehicle fetch.
    """
    __tablename__ = "fastag_wallet_transactions"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    transaction_type = Column(String(20), nullable=False)  # "DEBIT" or "CREDIT"
    api_calls_count = Column(Integer, nullable=False, default=1)
    rate_per_call = Column(Numeric(10, 2), nullable=False, default=1.50)
    amount = Column(Numeric(10, 2), nullable=False, default=1.50)
    vehicle_number = Column(String(30), nullable=True, index=True)
    description = Column(String(255), nullable=False)
    balance_after = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)


class SimWalletTransaction(TenantBase):
    """
    Stores tenant-specific audit ledger transactions for SIM Based Tracking telemetry wallet money.
    Stored directly in the tenant's isolated database.
    Tariff is strictly Rs. 8.50 per trip per 24 hours (day).
    """
    __tablename__ = "sim_wallet_transactions"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    transaction_type = Column(String(20), nullable=False)  # "DEBIT" or "CREDIT"
    trip_id = Column(String(100), nullable=True, index=True)
    vehicle_number = Column(String(30), nullable=True, index=True)
    rate_per_day = Column(Numeric(10, 2), nullable=False, default=8.50)
    days_billed = Column(Integer, nullable=False, default=1)
    amount = Column(Numeric(10, 2), nullable=False, default=8.50)
    balance_after = Column(Numeric(10, 2), nullable=False)
    description = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)


class TaxApiTransaction(TenantBase):
    """
    Stores tenant-specific audit ledger transactions and lookup counter records
    for GST and PAN API verifications in API Center (matching FASTag and SIM tracking pattern).
    """
    __tablename__ = "tax_api_transactions"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    api_type = Column(String(10), nullable=False, index=True)  # "GST" or "PAN"
    query_value = Column(String(50), nullable=False, index=True)  # GSTIN or PAN
    state_code = Column(String(10), nullable=True)
    trade_name = Column(String(255), nullable=True)
    legal_name = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="SUCCESS")  # "SUCCESS" or "FAILED"
    source = Column(String(50), nullable=True, default="API_CENTER")  # "API_CENTER", "BILLING_CLIENT", "VENDOR", etc.
    description = Column(String(255), nullable=True)
    credits_deducted = Column(Integer, default=1, nullable=False)
    balance_after = Column(Integer, nullable=True)
    counter_after = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)


# ==============================================================================
# Misc Accounting Masters (PRD §7.7)
# ==============================================================================

class GroupNature(str, enum.Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"


class PrimaryGroup(TenantBase):
    """
    Top-level accounting heads (Asset, Liability, Equity, Income, Expense).
    """
    __tablename__ = "misc_primary_groups"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "name", name="uq_misc_primary_groups_office_name"),
        UniqueConstraint("issuing_office_id", "code", name="uq_misc_primary_groups_office_code"),
    )
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=False, nullable=False)
    code = Column(String(50), unique=False, nullable=False, index=True)
    nature = Column(String(20), default=GroupNature.DEBIT.value, nullable=False)  # DEBIT or CREDIT
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    groups = relationship("GroupInPrimary", back_populates="primary_group", cascade="all, delete-orphan")


class GroupInPrimary(TenantBase):
    """
    Child group under PrimaryGroup (e.g. Current Assets, Sundry Debtors, Direct Income).
    """
    __tablename__ = "misc_groups_in_primary"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    primary_group_id = Column(Integer, ForeignKey("misc_primary_groups.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False, index=True)
    code = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    primary_group = relationship("PrimaryGroup", back_populates="groups", lazy="selectin")
    subgroups = relationship("SubgroupInGroup", back_populates="group", cascade="all, delete-orphan")
    accounts = relationship("Account", back_populates="group", cascade="all, delete-orphan")


class SubgroupInGroup(TenantBase):
    """
    Subgroup under GroupInPrimary (e.g. North Region Debtors, Local Fleet Fuel).
    """
    __tablename__ = "misc_subgroups_in_group"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("misc_groups_in_primary.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False, index=True)
    code = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    group = relationship("GroupInPrimary", back_populates="subgroups")
    accounts = relationship("Account", back_populates="subgroup")


class Account(TenantBase):
    """
    Leaf ledger account under Group / Subgroup.
    """
    __tablename__ = "misc_accounts"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    code = Column(String(50), nullable=False, index=True)
    group_id = Column(Integer, ForeignKey("misc_groups_in_primary.id"), nullable=False, index=True)
    subgroup_id = Column(Integer, ForeignKey("misc_subgroups_in_group.id"), nullable=True, index=True)
    opening_balance = Column(Numeric(12, 2), default=0.00, nullable=False)
    opening_balance_type = Column(String(10), default="DR", nullable=False)  # DR or CR
    consignee_id = Column(Integer, ForeignKey("general_consignees.id"), nullable=True)
    consigner_id = Column(Integer, ForeignKey("general_consigners.id"), nullable=True)
    vehicle_owner_id = Column(Integer, ForeignKey("transport_vehicle_owners.id"), nullable=True)
    billing_client_id = Column(Integer, ForeignKey("general_billing_clients.id"), nullable=True, index=True)
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    fastag_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    ledger_type = Column(String(80), nullable=True, index=True)
    employee_id = Column(Integer, ForeignKey("misc_employees.id"), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    group = relationship("GroupInPrimary", back_populates="accounts", lazy="selectin")
    subgroup = relationship("SubgroupInGroup", back_populates="accounts", lazy="selectin")
    ledger_entries = relationship("LedgerEntry", back_populates="account")
    billing_client = relationship("BillingClient", foreign_keys=[billing_client_id], lazy="selectin")
    vendor = relationship("Vendor", foreign_keys=[vendor_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")
    fastag_vehicle = relationship("CompanyVehicle", foreign_keys=[fastag_vehicle_id], lazy="selectin")
    company_bank_account = relationship("CompanyBankAccount", back_populates="account", uselist=False, lazy="selectin")
    employee = relationship("EmployeeMaster", foreign_keys=[employee_id], lazy="selectin")


class EmployeeMaster(TenantBase):
    """
    Employee accounting master with bank and salary details (PRD §7.7).
    """
    __tablename__ = "misc_employees"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    employee_code = Column(String(50), nullable=True, index=True)
    department = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    pan = Column(String(10), nullable=True)
    aadhaar_number = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    emergency_contact_name = Column(String(100), nullable=True)
    emergency_contact_phone = Column(String(50), nullable=True)
    blood_group = Column(String(10), nullable=True)
    bank_account_number = Column(String(50), nullable=True)
    bank_name = Column(String(100), nullable=True)
    ifsc_code = Column(String(20), nullable=True)
    date_of_joining = Column(Date, nullable=True)
    salary = Column(Numeric(12, 2), default=0.00, nullable=False)
    is_imprest_active = Column(Boolean, default=False, nullable=False)
    imprest_limit = Column(Numeric(12, 2), default=0.00, nullable=False)
    imprest_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    imprest_account = relationship(
        "Account",
        foreign_keys=[imprest_account_id],
        post_update=True,
        lazy="selectin",
    )


class ChargeHead(TenantBase):
    """
    Invoice / Billing Charge Heads (Freight, Loading, Hamali, Toll, Detention, etc.).
    """
    __tablename__ = "misc_charge_heads"
    __table_args__ = (UniqueConstraint("issuing_office_id", "code", name="uq_misc_charge_heads_office_code"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    code = Column(String(50), unique=False, nullable=False, index=True)
    charge_type = Column(String(20), default="ADDITION", nullable=False)  # ADDITION, DEDUCTION
    default_rate = Column(Numeric(12, 2), default=0.00, nullable=False)
    tax_category_id = Column(Integer, ForeignKey("misc_tax_categories.id"), nullable=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    tax_category = relationship("TaxCategory", lazy="selectin")
    account = relationship("Account", foreign_keys=[account_id], lazy="selectin")


class TaxCategory(TenantBase):
    """
    GST Tax categories (5%, 12%, 18%, 28%, RCM GTA, Exempt).
    """
    __tablename__ = "misc_tax_categories"
    __table_args__ = (UniqueConstraint("issuing_office_id", "code", name="uq_misc_tax_categories_office_code"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    code = Column(String(50), unique=False, nullable=False, index=True)
    igst_rate = Column(Numeric(5, 2), default=0.00, nullable=False)
    cgst_rate = Column(Numeric(5, 2), default=0.00, nullable=False)
    sgst_rate = Column(Numeric(5, 2), default=0.00, nullable=False)
    is_rcm = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


# ==============================================================================
# Accounts Module & Double-Entry Vouchers (PRD §7.6 & Architecture §9)
# ==============================================================================

class VoucherType(str, enum.Enum):
    TRANSPORT_INVOICE = "TRANSPORT_INVOICE"
    GENERAL_INVOICE = "GENERAL_INVOICE"
    PROFORMA_INVOICE = "PROFORMA_INVOICE"
    NORMAL_PURCHASE = "NORMAL_PURCHASE"
    GENERAL_PURCHASE = "GENERAL_PURCHASE"
    RECEIPT_VOUCHER = "RECEIPT_VOUCHER"
    PAYMENT_VOUCHER = "PAYMENT_VOUCHER"
    PAYMENT_ATH = "PAYMENT_ATH"  # Advance To Hired
    PAYMENT_BTH = "PAYMENT_BTH"  # Balance To Hired
    PAYMENT_ATD = "PAYMENT_ATD"  # Advance To Driver
    HIRE_CHALLAN = "HIRE_CHALLAN"
    DRIVER_SETTLEMENT = "DRIVER_SETTLEMENT"
    VEHICLE_ACCOUNTING = "VEHICLE_ACCOUNTING"
    CREDIT_NOTE = "CREDIT_NOTE"
    DEBIT_NOTE = "DEBIT_NOTE"
    GENERAL_VOUCHER = "GENERAL_VOUCHER"
    CONTRA_VOUCHER = "CONTRA_VOUCHER"
    JOURNAL_VOUCHER = "JOURNAL_VOUCHER"
    TRIP_ADVANCE = "TRIP_ADVANCE"
    TRIP_EXPENSE = "TRIP_EXPENSE"
    FASTAG_EXPENSE = "FASTAG_EXPENSE"


class Voucher(TenantBase):
    """
    Master accounting voucher posting to balanced double-entry ledger entries.
    """
    __tablename__ = "accounts_vouchers"
    __table_args__ = (UniqueConstraint("issuing_office_id", "voucher_number", name="uq_accounts_vouchers_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    voucher_number = Column(String(50), unique=False, nullable=False, index=True)
    voucher_type = Column(String(50), nullable=False, index=True)
    voucher_date = Column(Date, default=date.today, nullable=False, index=True)
    party_name = Column(String(200), nullable=True, index=True)
    party_type = Column(String(50), nullable=True)  # CONSIGNER, CONSIGNEE, VEHICLE_OWNER, EMPLOYEE, OTHER
    reference_number = Column(String(100), nullable=True)
    reference_date = Column(Date, nullable=True)
    total_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    tax_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    net_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    narration = Column(Text, nullable=True)

    # Void tracking per rules.md §7 (reversing entry, never hard delete)
    is_void = Column(Boolean, default=False, nullable=False, index=True)
    void_reason = Column(Text, nullable=True)
    voided_at = Column(DateTime(timezone=True), nullable=True)
    voided_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Cross-module links
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    hire_challan_id = Column(Integer, ForeignKey("transport_hire_challans.id"), nullable=True, index=True)
    own_truck_challan_id = Column(Integer, ForeignKey("transport_own_truck_challans.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)  # Primary party ledger account
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    billing_client_id = Column(Integer, ForeignKey("general_billing_clients.id"), nullable=True, index=True)
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    bank_statement_line_id = Column(Integer, nullable=True, index=True)

    # Tally-style bill-wise & tax tracking
    due_date = Column(Date, nullable=True)
    credit_period_days = Column(Integer, default=30, nullable=True)
    paid_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    balance_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    payment_status = Column(String(50), default="UNPAID", nullable=False, index=True)
    gst_treatment = Column(String(50), default="FCM", nullable=False)
    place_of_supply = Column(String(100), nullable=True)
    party_gstin = Column(String(15), nullable=True)
    cost_center = Column(String(100), nullable=True)
    tax_breakup = Column(JSON, default=dict, nullable=True)
    against_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    note_category = Column(String(50), nullable=True, index=True)
    reason_code = Column(String(50), nullable=True)
    attachment_url = Column(Text, nullable=True)
    itc_eligibility = Column(String(50), default="ELIGIBLE", nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    items = relationship("VoucherItem", back_populates="voucher", cascade="all, delete-orphan", lazy="selectin")
    ledger_entries = relationship("LedgerEntry", back_populates="voucher", cascade="all, delete-orphan", lazy="selectin")
    lr = relationship("LR", lazy="selectin")
    hire_challan = relationship("HireChallan", foreign_keys=[hire_challan_id], lazy="selectin")
    einvoice = relationship("EInvoiceRecord", back_populates="voucher", uselist=False, lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    billing_client = relationship("BillingClient", foreign_keys=[billing_client_id], lazy="selectin")
    vendor = relationship("Vendor", foreign_keys=[vendor_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    company_bank_account = relationship("CompanyBankAccount", foreign_keys=[company_bank_account_id], lazy="selectin")
    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")
    against_voucher = relationship("Voucher", remote_side=[id], foreign_keys=[against_voucher_id])
    bill_allocations = relationship("BillAllocation", back_populates="invoice", foreign_keys="BillAllocation.invoice_id", cascade="all, delete-orphan", lazy="selectin")
    allocations_made = relationship("BillAllocation", back_populates="voucher", foreign_keys="BillAllocation.voucher_id", cascade="all, delete-orphan", lazy="selectin")


class VoucherItem(TenantBase):
    """
    Line items for invoices and purchases.
    """
    __tablename__ = "accounts_voucher_items"

    id = Column(Integer, primary_key=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=False, index=True)
    charge_head_id = Column(Integer, ForeignKey("misc_charge_heads.id"), nullable=True)
    description = Column(String(255), nullable=False)
    quantity = Column(Numeric(12, 2), default=1.00, nullable=False)
    rate = Column(Numeric(12, 2), default=0.00, nullable=False)
    tax_category_id = Column(Integer, ForeignKey("misc_tax_categories.id"), nullable=True)
    hsn_sac = Column(String(20), nullable=True)
    discount_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    tax_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    total_amount = Column(Numeric(12, 2), default=0.00, nullable=False)

    voucher = relationship("Voucher", back_populates="items")
    charge_head = relationship("ChargeHead", lazy="selectin")
    tax_category = relationship("TaxCategory", lazy="selectin")


class LedgerEntry(TenantBase):
    """
    Individual debit/credit ledger posting.
    Invariant: sum(debit_amount) == sum(credit_amount) per voucher.
    """
    __tablename__ = "accounts_ledger_entries"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=False, index=True)
    entry_date = Column(Date, default=date.today, nullable=False, index=True)
    debit_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    credit_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    narration = Column(Text, nullable=True)
    is_reversal = Column(Boolean, default=False, nullable=False)
    is_cleared = Column(Boolean, default=False, nullable=True, index=True)
    clearance_date = Column(Date, nullable=True)
    cleared_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    cleared_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    voucher = relationship("Voucher", back_populates="ledger_entries")
    account = relationship("Account", back_populates="ledger_entries", lazy="selectin")


class BillAllocation(TenantBase):
    """
    Tally Prime style Bill-by-Bill adjustment tracking between Invoices and Receipts/Credit/Debit Notes.
    """
    __tablename__ = "accounts_bill_allocations"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id", ondelete="CASCADE"), nullable=False, index=True)
    invoice_id = Column(Integer, ForeignKey("accounts_vouchers.id", ondelete="CASCADE"), nullable=False, index=True)
    allocated_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    tds_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    discount_amount = Column(Numeric(12, 2), default=0.00, nullable=False)
    total_settled = Column(Numeric(12, 2), default=0.00, nullable=False)
    adjustment_type = Column(String(50), default="AGAINST_REF", nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    voucher = relationship("Voucher", back_populates="allocations_made", foreign_keys=[voucher_id])
    invoice = relationship("Voucher", back_populates="bill_allocations", foreign_keys=[invoice_id])


# ==============================================================================
# E-Invoicing Module (PRD §7.5)
# ==============================================================================

class EInvoiceStatus(str, enum.Enum):
    GENERATED = "GENERATED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class EInvoiceRecord(TenantBase):
    """
    E-Invoice (IRN) generated record.
    INTEGRATION POINT: UNKNOWN / NEEDS VERIFICATION — GSP provider (ClearTax / Masters India /
    Cygnet / NIC Direct) not yet confirmed per PRD §11.
    """
    __tablename__ = "einvoicing_records"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), unique=True, nullable=False, index=True)
    irn = Column(String(64), unique=True, nullable=False, index=True)
    ack_number = Column(String(50), nullable=False)
    ack_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    signed_invoice = Column(Text, nullable=True)
    signed_qr_code = Column(Text, nullable=True)
    status = Column(String(20), default=EInvoiceStatus.GENERATED.value, nullable=False, index=True)
    cancel_reason = Column(String(100), nullable=True)
    cancel_remarks = Column(Text, nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    taxpayer_gstin = Column(String(15), nullable=True)
    legal_name = Column(String(255), nullable=True)
    trade_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    voucher = relationship("Voucher", back_populates="einvoice", lazy="selectin")


# ==============================================================================
# Fleet Management Module (PRD §7.10)
# ==============================================================================

class TripExpense(TenantBase):
    """
    On-road trip expense voucher & full trip settlement sheet (Diesel, Toll/FASTag, Driver Allowance, etc.).
    Linked to Hire Challan, LR, Vehicle, Vendor, Driver, and balanced double-entry Voucher.
    """
    __tablename__ = "fleet_trip_expenses"
    __table_args__ = (UniqueConstraint("issuing_office_id", "expense_number", name="uq_fleet_trip_expenses_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    expense_number = Column(String(50), unique=False, nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    job_id = Column(Integer, ForeignKey("transport_jobs.id"), nullable=True, index=True)
    hire_challan_id = Column(Integer, ForeignKey("transport_hire_challans.id"), nullable=True, index=True)
    own_truck_challan_id = Column(Integer, ForeignKey("transport_own_truck_challans.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    paid_by = Column(String(30), nullable=True, index=True)  # DRIVER or COMPANY
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    credit_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    expense_category = Column(String(50), nullable=False, index=True)  # DIESEL, TOLL, MAINTENANCE, DRIVER_ALLOWANCE, POLICE_RTO, LOADING_UNLOADING, MISC, SETTLEMENT
    amount = Column(Numeric(12, 2), default=0, nullable=False)
    payment_mode = Column(String(50), default="PETROCARD", nullable=False)  # PETROCARD, FASTAG, CASH, BANK, UPI
    expense_date = Column(Date, default=date.today, nullable=False, index=True)
    from_date = Column(Date, nullable=True)
    to_date = Column(Date, nullable=True)
    receipt_number = Column(String(100), nullable=True)
    odometer_km = Column(Integer, nullable=True)
    opening_km = Column(Integer, nullable=True)
    closing_km = Column(Integer, nullable=True)
    total_km = Column(Integer, nullable=True)
    fuel_liters = Column(Numeric(10, 2), nullable=True)
    plaza_name = Column(String(150), nullable=True)  # For FASTag/Toll expenses
    advance_total = Column(Numeric(12, 2), default=0, nullable=False)
    driver_expense_total = Column(Numeric(12, 2), default=0, nullable=False)
    fastag_amount = Column(Numeric(12, 2), default=0, nullable=False)
    net_settlement_amount = Column(Numeric(12, 2), default=0, nullable=False)
    driver_outstanding_balance = Column(Numeric(12, 2), default=0, nullable=False)
    is_settlement = Column(Boolean, default=False, nullable=False)
    settlement_allocations = Column(JSON, default=list, nullable=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    status = Column(String(50), default="APPROVED", nullable=False, index=True)  # APPROVED, PENDING, REJECTED, VOIDED
    is_void = Column(Boolean, default=False, nullable=False, index=True)
    created_by_user_id = Column(Integer, nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", lazy="selectin")
    job = relationship("Job", lazy="selectin")
    hire_challan = relationship("HireChallan", foreign_keys=[hire_challan_id], lazy="selectin")
    own_truck_challan = relationship("OwnTruckChallan", foreign_keys=[own_truck_challan_id], lazy="selectin")
    vendor = relationship("Vendor", foreign_keys=[vendor_id], lazy="selectin")
    driver = relationship("Driver", lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    driver_account = relationship("Account", foreign_keys=[driver_account_id], lazy="selectin")
    credit_account = relationship("Account", foreign_keys=[credit_account_id], lazy="selectin")
    voucher = relationship("Voucher", foreign_keys=[voucher_id], lazy="selectin")
    lines = relationship("TripExpenseLine", back_populates="trip_expense", cascade="all, delete-orphan", lazy="selectin", order_by="TripExpenseLine.id")


class TripExpenseLine(TenantBase):
    """
    Itemized LR/GR expense & KM rows for a Trip Expense Settlement / Voucher.
    """
    __tablename__ = "fleet_trip_expense_lines"

    id = Column(Integer, primary_key=True, index=True)
    trip_expense_id = Column(Integer, ForeignKey("fleet_trip_expenses.id", ondelete="CASCADE"), nullable=False, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    lr_number = Column(String(50), nullable=True)
    expense_category = Column(String(50), default="MISC", nullable=False)
    advance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    amount_release = Column(Numeric(12, 2), default=0, nullable=False)
    particulars = Column(String(255), nullable=True)
    expense_amount = Column(Numeric(12, 2), default=0, nullable=False)
    opening_km = Column(Integer, nullable=True)
    closing_km = Column(Integer, nullable=True)
    total_km = Column(Integer, nullable=True)
    remarks = Column(String(255), nullable=True)

    trip_expense = relationship("TripExpense", back_populates="lines")
    lr = relationship("LR", lazy="selectin")


class TripAdvance(TenantBase):
    """
    Driver / Trip Advance Voucher (TADV) with HC/LR/Vendor linkage and balanced Dr/Cr lines.
    Settles against trip expenses and vouchers.
    """
    __tablename__ = "fleet_trip_advances"
    __table_args__ = (UniqueConstraint("issuing_office_id", "advance_number", name="uq_fleet_trip_advances_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    advance_number = Column(String(50), unique=False, nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    hire_challan_id = Column(Integer, ForeignKey("transport_hire_challans.id"), nullable=True, index=True)
    own_truck_challan_id = Column(Integer, ForeignKey("transport_own_truck_challans.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    vendor_id = Column(Integer, ForeignKey("general_vendors.id"), nullable=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    debit_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("misc_employees.id"), nullable=True)
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=True)
    payment_type = Column(String(50), default="TRIP_ADVANCE", nullable=False)  # TRIP_ADVANCE, DRIVER_FOODING, OWNED_VEHICLE_FUEL, FASTAG, OTHERS
    transaction_type = Column(String(50), default="BANK_PAYMENT", nullable=False)  # BANK_PAYMENT, CASH_PAYMENT, STAFF_PAYMENT
    instrument_type = Column(String(30), nullable=True)  # Cheque, NEFT, RTGS, UPI
    instrument_number = Column(String(100), nullable=True)
    advance_amount = Column(Numeric(12, 2), default=0, nullable=False)
    settled_amount = Column(Numeric(12, 2), default=0, nullable=False)
    balance_due = Column(Numeric(12, 2), default=0, nullable=False)
    payment_mode = Column(String(50), default="BANK_TRANSFER", nullable=False)  # BANK_TRANSFER, CASH, UPI, PETROCARD, STAFF_IMPREST
    advance_date = Column(Date, default=date.today, nullable=False, index=True)
    settlement_date = Column(Date, nullable=True)
    trip_expense_id = Column(Integer, ForeignKey("fleet_trip_expenses.id"), nullable=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    status = Column(String(50), default="OPEN", nullable=False, index=True)  # OPEN, PARTIALLY_SETTLED, SETTLED, VOIDED
    is_void = Column(Boolean, default=False, nullable=False, index=True)
    created_by_user_id = Column(Integer, nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", lazy="selectin")
    hire_challan = relationship("HireChallan", foreign_keys=[hire_challan_id], lazy="selectin")
    own_truck_challan = relationship("OwnTruckChallan", foreign_keys=[own_truck_challan_id], lazy="selectin")
    vendor = relationship("Vendor", foreign_keys=[vendor_id], lazy="selectin")
    driver = relationship("Driver", lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    debit_account = relationship("Account", foreign_keys=[debit_account_id], lazy="selectin")
    driver_account = relationship("Account", foreign_keys=[driver_account_id], lazy="selectin")
    employee = relationship("EmployeeMaster", foreign_keys=[employee_id], lazy="selectin")
    company_bank_account = relationship("CompanyBankAccount", foreign_keys=[company_bank_account_id], lazy="selectin")
    voucher = relationship("Voucher", foreign_keys=[voucher_id], lazy="selectin")
    lines = relationship("TripAdvanceLine", back_populates="trip_advance", cascade="all, delete-orphan", lazy="selectin", order_by="TripAdvanceLine.id")


class TripAdvanceLine(TenantBase):
    """
    Double-entry Dr/Cr ledger lines for a Trip Advance Voucher (TADV).
    """
    __tablename__ = "fleet_trip_advance_lines"

    id = Column(Integer, primary_key=True, index=True)
    trip_advance_id = Column(Integer, ForeignKey("fleet_trip_advances.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=False, index=True)
    ref_no = Column(String(100), nullable=True)
    dr_cr = Column(String(5), nullable=False)  # DR or CR
    amount = Column(Numeric(12, 2), default=0, nullable=False)
    narration = Column(String(255), nullable=True)

    trip_advance = relationship("TripAdvance", back_populates="lines")
    account = relationship("Account", lazy="selectin")


class FastagExpense(TenantBase):
    """
    FASTag Expense Booking Voucher with Trip Expense references
    and balanced double-entry accounting lines.
    """
    __tablename__ = "fleet_fastag_expenses"
    __table_args__ = (UniqueConstraint("issuing_office_id", "expense_number", name="uq_fleet_fastag_expenses_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    expense_number = Column(String(50), unique=False, nullable=False, index=True)
    expense_date = Column(Date, default=date.today, nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    trip_expense_id = Column(Integer, ForeignKey("fleet_trip_expenses.id"), nullable=True, index=True)
    trip_no = Column(String(100), nullable=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    from_location = Column(String(150), nullable=True)
    to_location = Column(String(150), nullable=True)
    from_date = Column(Date, nullable=True)
    to_date = Column(Date, nullable=True)
    amount = Column(Numeric(12, 2), default=0, nullable=False)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    status = Column(String(50), default="POSTED", nullable=False, index=True)  # POSTED, VOIDED
    is_void = Column(Boolean, default=False, nullable=False, index=True)
    created_by_user_id = Column(Integer, nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", foreign_keys=[lr_id], lazy="selectin")
    trip_expense = relationship("TripExpense", foreign_keys=[trip_expense_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    voucher = relationship("Voucher", foreign_keys=[voucher_id], lazy="selectin")
    lines = relationship(
        "FastagExpenseLine",
        back_populates="fastag_expense",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="FastagExpenseLine.id",
    )


class FastagExpenseLine(TenantBase):
    """
    Double-entry Dr/Cr ledger lines for a FASTag Expense Voucher (Row 1 = DR, Row 2+ = CR).
    """
    __tablename__ = "fleet_fastag_expense_lines"

    id = Column(Integer, primary_key=True, index=True)
    fastag_expense_id = Column(Integer, ForeignKey("fleet_fastag_expenses.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=False, index=True)
    ref_no = Column(String(100), nullable=True)
    dr_cr = Column(String(5), nullable=False)  # DR or CR
    amount = Column(Numeric(12, 2), default=0, nullable=False)
    narration = Column(String(255), nullable=True)

    fastag_expense = relationship("FastagExpense", back_populates="lines")
    account = relationship("Account", lazy="selectin")


class VehicleDocument(TenantBase):
    """
    Vehicle compliance documents (Fitness, Insurance, National Permit, PUC, Road Tax).
    """
    __tablename__ = "fleet_vehicle_documents"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    vehicle_type = Column(String(20), default="COMPANY", nullable=False)  # COMPANY or MARKET
    doc_type = Column(String(50), nullable=False, index=True)  # FITNESS_CERT, INSURANCE, NATIONAL_PERMIT, PUC, ROAD_TAX, REGISTRATION_RC
    document_number = Column(String(100), nullable=False)
    issuing_authority = Column(String(200), nullable=True)
    valid_from = Column(Date, nullable=True)
    valid_till = Column(Date, nullable=False, index=True)
    file_url = Column(String(500), nullable=True)
    status = Column(String(50), default="VALID", nullable=False, index=True)  # VALID, EXPIRING_SOON, EXPIRED
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class VehicleHealthRecord(TenantBase):
    """
    Vehicle telematics diagnostics, mechanical health, and current operational status.
    """
    __tablename__ = "fleet_vehicle_health"
    __table_args__ = (UniqueConstraint("issuing_office_id", "vehicle_number", name="uq_fleet_vehicle_health_office_num"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    vehicle_number = Column(String(20), unique=False, nullable=False, index=True)
    odometer_km = Column(Integer, default=0, nullable=False)
    engine_health = Column(String(50), default="GOOD", nullable=False)  # GOOD, ATTENTION_NEEDED, CRITICAL
    battery_status = Column(String(50), default="HEALTHY", nullable=False)  # HEALTHY, CHECK_VOLTAGE, REPLACE
    last_service_km = Column(Integer, default=0, nullable=False)
    last_service_date = Column(Date, nullable=True)
    next_service_km = Column(Integer, default=10000, nullable=False)
    next_service_due_date = Column(Date, nullable=True)
    fitness_expiry = Column(Date, nullable=True)
    insurance_expiry = Column(Date, nullable=True)
    puc_expiry = Column(Date, nullable=True)
    status = Column(String(50), default="ROADWORTHY", nullable=False, index=True)  # ROADWORTHY, IN_WORKSHOP, SERVICE_OVERDUE
    current_status = Column(String(50), default="AVAILABLE", nullable=False, index=True)  # AVAILABLE, IN_TRANSIT, LOADING, UNLOADING, UNDER_MAINTENANCE
    current_location = Column(String(150), nullable=True)
    active_lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True)
    active_driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True)
    last_inspected_at = Column(DateTime(timezone=True), nullable=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    lr = relationship("LR", lazy="selectin")
    driver = relationship("Driver", lazy="selectin")


class TyreRecord(TenantBase):
    """
    Tyre inventory, axle fitment, tread depth wear inspection, and retreading lifecycle.
    """
    __tablename__ = "fleet_tyres"
    __table_args__ = (UniqueConstraint("issuing_office_id", "serial_number", name="uq_fleet_tyres_office_sn"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(String(50), unique=False, nullable=False, index=True)
    brand = Column(String(100), nullable=False)
    size = Column(String(50), nullable=False)
    vehicle_number = Column(String(20), nullable=True, index=True)
    axle_position = Column(String(50), nullable=True)  # e.g. Front Right (FR), Front Left (FL), Rear Axle 1 Outer (R1O), Spare
    initial_tread_depth_mm = Column(Numeric(5, 2), default=15.0, nullable=False)
    current_tread_depth_mm = Column(Numeric(5, 2), default=15.0, nullable=False)
    installed_date = Column(Date, nullable=True)
    installed_odometer_km = Column(Integer, default=0, nullable=False)
    total_km_run = Column(Integer, default=0, nullable=False)
    purchase_cost = Column(Numeric(12, 2), default=0, nullable=False)
    status = Column(String(50), default="MOUNTED_GOOD", nullable=False, index=True)  # MOUNTED_GOOD, RETREAD_DUE, RETREADED, SCRAPPED
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class RepairServiceRecord(TenantBase):
    """
    Workshop maintenance and repair job cards.
    """
    __tablename__ = "fleet_repair_services"
    __table_args__ = (UniqueConstraint("issuing_office_id", "job_card_number", name="uq_fleet_repair_services_office_jc"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    job_card_number = Column(String(50), unique=False, nullable=False, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)
    service_type = Column(String(50), nullable=False, index=True)  # SCHEDULED_PM, BREAKDOWN_REPAIR, OIL_CHANGE, BRAKE_OVERHAUL, TYRE_SERVICE, BODY_ACCIDENT
    workshop_name = Column(String(150), nullable=False)
    service_date = Column(Date, default=date.today, nullable=False)
    completion_date = Column(Date, nullable=True)
    odometer_km = Column(Integer, default=0, nullable=False)
    description_of_work = Column(Text, nullable=True)
    parts_cost = Column(Numeric(12, 2), default=0, nullable=False)
    labor_cost = Column(Numeric(12, 2), default=0, nullable=False)
    total_cost = Column(Numeric(12, 2), default=0, nullable=False)
    invoice_number = Column(String(100), nullable=True)
    status = Column(String(50), default="COMPLETED", nullable=False, index=True)  # SCHEDULED, IN_PROGRESS, COMPLETED
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


# ==============================================================================
# Settings & Profile Module Models (PRD §7.11 & §7.12, Phase 6)
# ==============================================================================

class SeriesCategory(TenantBase):
    """
    Document series categories (e.g. Transport Documents, Accounts Vouchers, Billing).
    """
    __tablename__ = "settings_series_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    code = Column(String(50), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    series_list = relationship("SeriesMaster", back_populates="category", cascade="all, delete-orphan")


class SeriesMaster(TenantBase):
    """
    Numbering series sequences for documents (LR, Invoices, Vouchers, Challans).
    """
    __tablename__ = "settings_series_masters"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("settings_series_categories.id"), nullable=True, index=True)
    document_type = Column(String(100), nullable=False, index=True)  # e.g., 'LR', 'INVOICE', 'HIRE_CHALLAN', 'RECEIPT_VOUCHER'
    prefix = Column(String(50), nullable=False)  # e.g., 'LR-2026-'
    suffix = Column(String(50), default="", nullable=True)
    starting_number = Column(Integer, default=1, nullable=False)
    current_number = Column(Integer, default=1, nullable=False)
    end_number = Column(Integer, nullable=True)
    include_month = Column(Boolean, default=False, nullable=False)
    number_length = Column(Integer, default=4, nullable=False)
    financial_year = Column(String(20), default="2026-2027", nullable=False)
    series_mode = Column(String(20), default="AUTOMATIC", nullable=False)
    series_name = Column(String(100), nullable=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    is_default = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    category = relationship("SeriesCategory", back_populates="series_list")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")


class AdminSetting(TenantBase):
    """
    Tenant global operational parameters and configurations (PRD §7.11).
    """
    __tablename__ = "settings_admin_settings"
    __table_args__ = (UniqueConstraint("issuing_office_id", "setting_key", name="uq_settings_admin_office_key"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=False, nullable=False, index=True)
    setting_value = Column(Text, nullable=False)
    category = Column(String(50), default="SYSTEM", nullable=False)  # SYSTEM, LOCALIZATION, GATEWAY, BILLING
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class UserActivity(TenantBase):
    """
    Audit log tracking all critical business actions per architecture.md §11.
    """
    __tablename__ = "settings_user_activities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    user_email = Column(String(255), nullable=False, index=True)
    user_name = Column(String(255), nullable=True)
    user_role = Column(String(50), nullable=False)
    action = Column(String(150), nullable=False, index=True)
    module = Column(String(100), nullable=False, index=True)
    entity_type = Column(String(100), nullable=True, index=True)
    entity_id = Column(String(100), nullable=True, index=True)
    entity_identifier = Column(String(255), nullable=True, index=True)
    office_id = Column(Integer, ForeignKey("profile_branches.id", ondelete="SET NULL"), nullable=True, index=True)
    office_name = Column(String(255), nullable=True)
    office_code = Column(String(50), nullable=True)
    status = Column(String(50), default="SUCCESS", nullable=False)
    details = Column(Text, nullable=True)
    details_json = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = relationship("User")
    office = relationship("Branch", lazy="selectin")



class Branch(TenantBase):
    """
    Company branch / operating hub master (PRD §7.12).
    """
    __tablename__ = "profile_branches"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100), default="Headquarters", server_default="Headquarters", nullable=False)
    state = Column(String(100), default="Delhi", server_default="Delhi", nullable=False)
    address = Column(Text, nullable=True)
    pincode = Column(String(20), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    gstin = Column(String(15), nullable=True)
    pan = Column(String(10), nullable=True)
    bank_name = Column(String(150), nullable=True)
    bank_account_no = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    bank_branch = Column(String(150), nullable=True)
    document_notes = Column(Text, nullable=True)
    is_head_office = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    company_bank_accounts = relationship("CompanyBankAccount", back_populates="issuing_office", foreign_keys="CompanyBankAccount.issuing_office_id", lazy="selectin")


class CompanyBankAccount(TenantBase):
    """
    Company Bank Account master linked to Issuing Office and Master Ledger.
    """
    __tablename__ = "company_bank_accounts"

    id = Column(Integer, primary_key=True, index=True)
    bank_name = Column(String(150), nullable=False, index=True)
    custom_bank_name = Column(String(150), nullable=True)
    account_holder_name = Column(String(255), nullable=False)
    account_number = Column(String(50), nullable=False, index=True)
    account_type = Column(String(50), default="Current", nullable=False)  # Current, Savings, Cash Credit, Overdraft, Other
    ifsc_code = Column(String(20), nullable=False, index=True)
    branch_name = Column(String(150), nullable=True)
    branch_address = Column(Text, nullable=True)
    micr_code = Column(String(20), nullable=True)
    upi_id = Column(String(100), nullable=True)
    currency = Column(String(10), default="INR", nullable=False)

    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=False, index=True)
    is_default = Column(Boolean, default=False, nullable=False, index=True)

    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=False, index=True)
    ledger_name = Column(String(255), nullable=False)
    ledger_group = Column(String(50), default="Bank Accounts", nullable=False)

    opening_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    opening_balance_date = Column(Date, nullable=True)
    opening_balance_type = Column(String(10), default="DR", nullable=False)  # DR or CR
    reconciliation_start_date = Column(Date, nullable=True)

    is_active = Column(Boolean, default=True, nullable=False, index=True)

    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], back_populates="company_bank_accounts", lazy="selectin")
    account = relationship("Account", foreign_keys=[account_id], back_populates="company_bank_account", lazy="selectin")
    created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
    updated_by = relationship("User", foreign_keys=[updated_by_id], lazy="selectin")


class EmailSetting(TenantBase):
    """
    Outbound SMTP email dispatch configuration (PRD §7.12).
    """
    __tablename__ = "profile_email_settings"
    __table_args__ = (UniqueConstraint("issuing_office_id", name="uq_profile_email_settings_office"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    smtp_host = Column(String(255), default="smtp.mailgun.org", nullable=False)
    smtp_port = Column(Integer, default=587, nullable=False)
    smtp_user = Column(String(255), nullable=True)
    smtp_password = Column(String(255), nullable=True)
    sender_email = Column(String(255), default="notifications@panthertms.com", nullable=False)
    sender_name = Column(String(100), default="PantherTMS Dispatch", nullable=False)
    use_tls = Column(Boolean, default=True, nullable=False)
    use_ssl = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class StaffEmailRecipient(TenantBase):
    """
    Staff / Internal notification recipients to receive operational email alerts
    (LR Bookings, Invoices, Delivery acknowledgments, Daily summaries).
    """
    __tablename__ = "staff_email_recipients"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    department = Column(String(100), nullable=True)  # Operations, Accounts, Dispatch, Management, Billing
    designation = Column(String(100), nullable=True)
    # Comma-separated list of subscribed event keys:
    # lr_booking, job_order, hire_challan, invoicing, pod_delivery, daily_summary
    notification_types = Column(String(500), default="lr_booking,invoicing,pod_delivery", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

class AIOperationIdempotency(TenantBase):
    """
    Durable database-enforced idempotency record for AI write operations (LR, Job, Hire Challan).
    Guarantees exactly-once transactional semantics across worker crashes,
    slow transactions exceeding Redis lock TTL, concurrent requests, and cache wipes.
    """
    __tablename__ = "ai_operation_idempotency"
    __table_args__ = (UniqueConstraint("issuing_office_id", "operation_id", name="uq_ai_idempotency_office_op"),)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    operation_id = Column(String(128), unique=False, index=True, nullable=False)
    tenant_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False)
    operation_type = Column(String(32), nullable=False)  # LR_CREATE, JOB_CREATE, HIRE_CHALLAN_CREATE
    status = Column(String(32), nullable=False, default="PENDING")  # PENDING, COMPLETED, FAILED
    entity_id = Column(Integer, nullable=True)
    entity_identifier = Column(String(128), nullable=True)
    response_payload = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


# ==============================================================================
# Bank Statement Import & Reconciliation (Auto BRS & Review Queue)
# ==============================================================================

class BankStatementImport(TenantBase):
    """
    Header record for imported bank statement files.
    """
    __tablename__ = "accounts_bank_statement_imports"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_hash = Column(String(64), nullable=False, index=True)  # SHA-256 for duplicate detection
    file_size_bytes = Column(Integer, nullable=True)
    account_number_in_file = Column(String(50), nullable=True)
    
    opening_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    closing_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    
    total_lines = Column(Integer, default=0, nullable=False)
    money_out_count = Column(Integer, default=0, nullable=False)
    money_out_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    money_in_count = Column(Integer, default=0, nullable=False)
    money_in_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    
    matched_count = Column(Integer, default=0, nullable=False)
    ready_count = Column(Integer, default=0, nullable=False)
    needs_decision_count = Column(Integer, default=0, nullable=False)
    skipped_count = Column(Integer, default=0, nullable=False)
    vouchers_created_count = Column(Integer, default=0, nullable=False)
    
    status = Column(String(50), default="IN_REVIEW", nullable=False, index=True)  # IN_REVIEW, COMPLETED, VOID
    void_reason = Column(Text, nullable=True)
    voided_at = Column(DateTime(timezone=True), nullable=True)
    voided_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    bank_account = relationship("CompanyBankAccount", foreign_keys=[company_bank_account_id], lazy="selectin")
    created_by = relationship("User", foreign_keys=[created_by_id], lazy="selectin")
    voided_by = relationship("User", foreign_keys=[voided_by_id], lazy="selectin")
    lines = relationship("BankStatementLine", back_populates="import_session", cascade="all, delete-orphan", lazy="selectin")


class BankStatementLine(TenantBase):
    """
    Individual transaction line from bank statement review queue.
    """
    __tablename__ = "accounts_bank_statement_lines"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    import_id = Column(Integer, ForeignKey("accounts_bank_statement_imports.id", ondelete="CASCADE"), nullable=False, index=True)
    row_number = Column(Integer, nullable=False)
    transaction_id = Column(String(100), nullable=True, index=True)
    value_date = Column(Date, nullable=False, index=True)
    txn_posted_date = Column(String(100), nullable=True)
    cheque_number = Column(String(50), nullable=True)
    description = Column(Text, nullable=False)
    cr_dr = Column(String(10), nullable=False, index=True)  # DR (money out) or CR (money in)
    amount = Column(Numeric(14, 2), nullable=False)
    available_balance = Column(Numeric(14, 2), nullable=True)
    
    status = Column(String(50), default="NEEDS_DECISION", nullable=False, index=True)  # MATCHED, READY, NEEDS_DECISION, SKIPPED, POSTED, IGNORED
    skip_reason = Column(Text, nullable=True)
    ignore_reason = Column(Text, nullable=True)
    ignored_by = Column(String(100), nullable=True)
    ignored_at = Column(DateTime(timezone=True), nullable=True)
    
    suggested_party_type = Column(String(50), nullable=True)  # VENDOR, CLIENT, DRIVER, TRANSPORTER, STATUTORY, EXPENSE, CONTRA
    suggested_party_id = Column(Integer, nullable=True)
    suggested_party_name = Column(String(255), nullable=True)
    suggested_ledger_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    confidence_score = Column(Integer, default=0, nullable=False)
    
    suggested_voucher_type = Column(String(50), nullable=True)  # PAYMENT_VOUCHER, RECEIPT_VOUCHER, CONTRA_VOUCHER
    suggested_payment_type = Column(String(50), nullable=True)  # AGAINST_REF, DRIVER_ADVANCE, DIRECT_EXPENSE, ADVANCE, STATUTORY_PAYMENT, CONTRA, CLIENT_REFUND
    
    # Interactive questions (Step 7A)
    question_prompt = Column(Text, nullable=True)
    question_options = Column(JSON, nullable=True)
    question_answered = Column(Boolean, default=False, nullable=False)
    question_answer = Column(String(100), nullable=True)
    
    # Bill-by-bill matching and allocations (Step 4)
    bill_allocations_data = Column(JSON, nullable=True)  # List of {invoice_id, bill_number, balance_due, allocated_amount, remaining_balance}
    
    # Linking
    matched_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    matched_voucher_number = Column(String(50), nullable=True)
    created_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    created_voucher_number = Column(String(50), nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    import_session = relationship("BankStatementImport", back_populates="lines")
    suggested_ledger_account = relationship("Account", foreign_keys=[suggested_ledger_account_id], lazy="selectin")
    matched_voucher = relationship("Voucher", foreign_keys=[matched_voucher_id], lazy="selectin")
    created_voucher = relationship("Voucher", foreign_keys=[created_voucher_id], lazy="selectin")


class DriverSettlement(TenantBase):
    """
    Own-Vehicle Driver Settlement Voucher reconciling ATD advances, driver-paid trip expenses,
    additional company payments, and cash/bank refunds from driver.
    """
    __tablename__ = "fleet_driver_settlements"
    __table_args__ = (UniqueConstraint("issuing_office_id", "settlement_number", name="uq_fleet_driver_settlements_office_num"),)

    id = Column(Integer, primary_key=True, index=True)
    settlement_number = Column(String(50), unique=False, nullable=False, index=True)
    settlement_date = Column(Date, default=date.today, nullable=False, index=True)
    financial_year = Column(String(20), nullable=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    series_id = Column(Integer, ForeignKey("settings_series_masters.id"), nullable=True)

    own_truck_challan_id = Column(Integer, ForeignKey("transport_own_truck_challans.id"), nullable=True, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    vehicle_number = Column(String(20), nullable=False, index=True)

    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=False, index=True)
    driver_name = Column(String(150), nullable=True)
    driver_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)

    total_advance = Column(Numeric(12, 2), default=0, nullable=False)
    total_driver_expenses = Column(Numeric(12, 2), default=0, nullable=False)
    net_difference = Column(Numeric(12, 2), default=0, nullable=False)  # expenses - advances (+ payable to driver, - refund due)
    additional_payment_amount = Column(Numeric(12, 2), default=0, nullable=False)
    refund_received_amount = Column(Numeric(12, 2), default=0, nullable=False)
    outstanding_after_settlement = Column(Numeric(12, 2), default=0, nullable=False)

    payment_mode = Column(String(50), default="CASH", nullable=False)  # CASH, BANK, UPI, ADJUSTMENT
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=True)
    reference_number = Column(String(100), nullable=True)

    settled_advance_ids = Column(JSON, default=list, nullable=True)
    settled_expense_ids = Column(JSON, default=list, nullable=True)
    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    status = Column(String(50), default="SETTLED", nullable=False, index=True)  # SETTLED, PARTIALLY_SETTLED, VOIDED
    is_void = Column(Boolean, default=False, nullable=False, index=True)
    void_reason = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    own_truck_challan = relationship("OwnTruckChallan", foreign_keys=[own_truck_challan_id], lazy="selectin")
    lr = relationship("LR", foreign_keys=[lr_id], lazy="selectin")
    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    driver_account = relationship("Account", foreign_keys=[driver_account_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")
    company_bank_account = relationship("CompanyBankAccount", foreign_keys=[company_bank_account_id], lazy="selectin")
    voucher = relationship("Voucher", foreign_keys=[voucher_id], lazy="selectin")


class MasterAlias(TenantBase):
    """
    Alias learning for party and ledger resolution from bank statement narrations and UPI IDs.
    """
    __tablename__ = "accounts_master_aliases"
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    party_type = Column(String(50), nullable=False, index=True)  # VENDOR, CLIENT, DRIVER, VEHICLE_OWNER, ACCOUNT
    party_id = Column(Integer, nullable=False, index=True)
    alias_text = Column(String(255), nullable=False, index=True)
    upi_id = Column(String(100), nullable=True, index=True)
    party_name = Column(String(255), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class FinancialYearConfig(TenantBase):
    """Per-branch Financial Year accounting framework, carry-forward lineage, and close-lock state."""
    __tablename__ = "accounts_financial_years"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "financial_year", name="uq_fy_cfg_office_fy"),
    )

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=False, index=True)
    accounting_framework = Column(String(40), default="ICAI_AS", nullable=False)  # ICAI_AS, COMPANIES_AS_SCH_III_DIV_I, IND_AS_SCH_III_DIV_II
    entity_type = Column(String(40), default="PROPRIETORSHIP", nullable=False)  # PROPRIETORSHIP, PARTNERSHIP_LLP, COMPANY_NON_INDAS, COMPANY_INDAS
    is_closed = Column(Boolean, default=False, nullable=False, index=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    closed_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    carry_forward_from_fy = Column(String(20), nullable=True)
    carried_forward_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class AccountOpeningBalance(TenantBase):
    """FY-scoped opening balance per ledger account (prevents closed historical FY mutation)."""
    __tablename__ = "accounts_opening_balances"
    __table_args__ = (
        UniqueConstraint("account_id", "financial_year", name="uq_acc_opening_bal_fy"),
    )

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=False, index=True)
    financial_year = Column(String(20), nullable=False, index=True)
    opening_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    opening_balance_type = Column(String(10), default="DR", nullable=False)  # DR or CR
    source = Column(String(30), default="MANUAL", nullable=False)  # MANUAL, BULK_SAVE, MIGRATION, CARRY_FORWARD
    entry_mode = Column(String(30), default="FY_OPENING", nullable=False)  # FY_OPENING, MID_YEAR_MIGRATION
    as_of_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    updated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    account = relationship("Account", foreign_keys=[account_id])


class OpeningBalanceAuditLog(TenantBase):
    """Immutable audit trail for every opening balance edit, migration import, carry-forward, and FY lock."""
    __tablename__ = "accounts_opening_balance_audits"

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    financial_year = Column(String(20), nullable=False, index=True)
    account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True, index=True)
    account_code = Column(String(50), nullable=True)
    account_name = Column(String(200), nullable=True)
    previous_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    previous_type = Column(String(10), default="DR", nullable=False)
    new_balance = Column(Numeric(14, 2), default=0.00, nullable=False)
    new_type = Column(String(10), default="DR", nullable=False)
    action = Column(String(40), nullable=False, index=True)  # BULK_SAVE, MIGRATION_IMPORT, CARRY_FORWARD, FY_CLOSE, FY_REOPEN, FRAMEWORK_CHANGE
    accounting_framework = Column(String(40), nullable=True)
    reason = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)


# ==============================================================================
# FASTAG STATEMENT IMPORT, RECONCILIATION & DOUBLE-ENTRY ACCOUNTING
# ==============================================================================


class FastagIssuerAccount(TenantBase):
    """Configured FASTag issuer wallet account (shared pool or per-vehicle wallets) per company/office."""
    __tablename__ = "fleet_fastag_issuer_accounts"

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    issuer_name = Column(String(80), nullable=False, index=True)  # e.g. ICICI Bank, HDFC Bank, IDFC First
    account_label = Column(String(150), nullable=False)
    account_identifier = Column(String(120), nullable=True, index=True)  # Customer / Account / Corporate ID in statement
    wallet_mode = Column(String(20), default="SHARED_POOL", nullable=False)  # SHARED_POOL or PER_VEHICLE
    wallet_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True, index=True)
    low_balance_threshold = Column(Numeric(14, 2), default=5000.00, nullable=False)
    last_statement_closing_balance = Column(Numeric(14, 2), nullable=True)
    last_statement_date = Column(Date, nullable=True)
    default_parser_profile_id = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    wallet_account = relationship("Account", foreign_keys=[wallet_account_id], lazy="selectin")
    issuing_office = relationship("Branch", foreign_keys=[issuing_office_id], lazy="selectin")


class FastagParserProfile(TenantBase):
    """Versioned header-fingerprinted parser profile for FASTag issuer CSV/Excel/PDF statements."""
    __tablename__ = "fleet_fastag_parser_profiles"

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    issuer_account_id = Column(Integer, ForeignKey("fleet_fastag_issuer_accounts.id"), nullable=True, index=True)
    name = Column(String(150), nullable=False)
    issuer_name = Column(String(80), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)
    header_fingerprint = Column(String(128), nullable=False, index=True)
    header_row_index = Column(Integer, default=0, nullable=False)
    file_type = Column(String(20), default="EXCEL", nullable=False)  # EXCEL, CSV, PDF
    date_format = Column(String(60), default="%d/%m/%Y %H:%M:%S", nullable=False)
    amount_style = Column(String(30), default="SEPARATE_CR_DR", nullable=False)  # SEPARATE_CR_DR, SINGLE_SIGNED, AMOUNT_DR_CR_COL
    column_mapping = Column(JSON, default=dict, nullable=False)
    footer_keywords = Column(JSON, default=lambda: ["Total"], nullable=False)
    sheet_pattern = Column(String(100), nullable=True)
    is_builtin = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class FastagVehicleAlias(TenantBase):
    """Saved mapping from raw statement vehicle number or Tag ID to an existing CompanyVehicle."""
    __tablename__ = "fleet_fastag_vehicle_aliases"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "alias_type", "normalized_value", name="uq_fastag_veh_alias_scope"),
    )

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=False, index=True)
    alias_type = Column(String(20), nullable=False)  # VEHICLE_NO or TAG_ID
    normalized_value = Column(String(80), nullable=False, index=True)
    raw_value = Column(String(100), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")


class FastagPayerAlias(TenantBase):
    """Saved rule mapping a recharge description/reference pattern to a recurring payer (Bank/Cash/Employee/Driver)."""
    __tablename__ = "fleet_fastag_payer_aliases"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "normalized_pattern", name="uq_fastag_payer_alias_scope"),
    )

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    normalized_pattern = Column(String(150), nullable=False, index=True)
    source_type = Column(String(30), nullable=False)  # COMPANY_BANK, COMPANY_CASH, EMPLOYEE_IMPREST, DRIVER_ADVANCE
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("misc_employees.id"), nullable=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class FastagImportBatch(TenantBase):
    """Imported FASTag statement batch storing original file, hash, reconciliation checks, and posting summary."""
    __tablename__ = "fleet_fastag_import_batches"

    id = Column(Integer, primary_key=True, index=True)
    batch_number = Column(String(50), nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    issuer_account_id = Column(Integer, ForeignKey("fleet_fastag_issuer_accounts.id"), nullable=False, index=True)
    parser_profile_id = Column(Integer, ForeignKey("fleet_fastag_parser_profiles.id"), nullable=True, index=True)

    file_name = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)  # XLSX, XLS, CSV, PDF
    file_hash = Column(String(64), nullable=False, index=True)
    original_file_content = Column(LargeBinary, nullable=True)
    file_size_bytes = Column(Integer, default=0, nullable=False)

    is_pdf = Column(Boolean, default=False, nullable=False)
    is_scanned_pdf = Column(Boolean, default=False, nullable=False)
    requires_preview_confirmation = Column(Boolean, default=False, nullable=False)
    preview_confirmed = Column(Boolean, default=False, nullable=False)

    status = Column(String(30), default="IN_REVIEW", nullable=False, index=True)  # NEEDS_MAPPING, IN_REVIEW, POSTED, UNDONE, REJECTED
    opening_balance = Column(Numeric(14, 2), nullable=True)
    closing_balance = Column(Numeric(14, 2), nullable=True)
    expected_closing_balance = Column(Numeric(14, 2), nullable=True)
    footer_cr_total = Column(Numeric(14, 2), nullable=True)
    footer_dr_total = Column(Numeric(14, 2), nullable=True)
    parsed_cr_total = Column(Numeric(14, 2), default=0.00, nullable=False)
    parsed_dr_total = Column(Numeric(14, 2), default=0.00, nullable=False)

    total_rows = Column(Integer, default=0, nullable=False)
    toll_rows = Column(Integer, default=0, nullable=False)
    toll_total = Column(Numeric(14, 2), default=0.00, nullable=False)
    recharge_rows = Column(Integer, default=0, nullable=False)
    recharge_total = Column(Numeric(14, 2), default=0.00, nullable=False)
    refund_rows = Column(Integer, default=0, nullable=False)
    refund_total = Column(Numeric(14, 2), default=0.00, nullable=False)
    fee_rows = Column(Integer, default=0, nullable=False)
    fee_total = Column(Numeric(14, 2), default=0.00, nullable=False)
    other_rows = Column(Integer, default=0, nullable=False)

    duplicate_skipped_count = Column(Integer, default=0, nullable=False)
    zero_amount_skipped_count = Column(Integer, default=0, nullable=False)
    posted_count = Column(Integer, default=0, nullable=False)
    review_pending_count = Column(Integer, default=0, nullable=False)
    unknown_vehicle_count = Column(Integer, default=0, nullable=False)
    unassigned_trip_count = Column(Integer, default=0, nullable=False)

    reconciliation_passed = Column(Boolean, default=True, nullable=False)
    reconciliation_diff = Column(Numeric(14, 2), default=0.00, nullable=False)
    reconciliation_message = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)

    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    uploaded_by_name = Column(String(255), nullable=True)
    posted_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    posted_at = Column(DateTime(timezone=True), nullable=True)
    undone_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    undone_at = Column(DateTime(timezone=True), nullable=True)
    undo_reason = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    issuer_account = relationship("FastagIssuerAccount", foreign_keys=[issuer_account_id], lazy="selectin")
    parser_profile = relationship("FastagParserProfile", foreign_keys=[parser_profile_id], lazy="selectin")
    rows = relationship(
        "FastagImportRow",
        back_populates="batch",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="FastagImportRow.row_number",
    )


class FastagImportRow(TenantBase):
    """Individual parsed statement row, matching result, review answer, duplicate guard, and posted voucher link."""
    __tablename__ = "fleet_fastag_import_rows"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(Integer, ForeignKey("fleet_fastag_import_batches.id", ondelete="CASCADE"), nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    issuer_account_id = Column(Integer, ForeignKey("fleet_fastag_issuer_accounts.id"), nullable=False, index=True)
    row_number = Column(Integer, nullable=False)

    txn_datetime = Column(DateTime(timezone=True), nullable=True, index=True)
    txn_date = Column(Date, nullable=True, index=True)
    processed_datetime = Column(DateTime(timezone=True), nullable=True)
    vehicle_no_raw = Column(String(60), nullable=True)
    vehicle_no_norm = Column(String(30), nullable=True, index=True)
    tag_id = Column(String(80), nullable=True, index=True)
    plaza_code = Column(String(60), nullable=True, index=True)
    plaza_name = Column(String(200), nullable=True)
    activity = Column(String(120), nullable=True)
    description = Column(Text, nullable=True)
    txn_id = Column(String(120), nullable=True, index=True)
    fallback_hash = Column(String(64), nullable=False, index=True)
    dedup_key = Column(String(180), nullable=False, index=True)
    active_dedup_token = Column(String(220), unique=True, nullable=True, index=True)

    row_type = Column(String(30), nullable=False, index=True)  # TOLL, RECHARGE, REFUND, FEE, TRANSFER, DEPOSIT, TAX_PARKED, OTHER
    sub_type = Column(String(50), nullable=True)
    dr_cr = Column(String(4), nullable=False)  # DR or CR
    amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    running_balance = Column(Numeric(14, 2), nullable=True)
    balance_chain_valid = Column(Boolean, nullable=True)
    balance_chain_error = Column(Text, nullable=True)
    raw_row = Column(JSON, default=dict, nullable=False)

    company_vehicle_id = Column(Integer, ForeignKey("transport_company_vehicles.id"), nullable=True, index=True)
    lr_id = Column(Integer, ForeignKey("transport_lrs.id"), nullable=True, index=True)
    own_truck_challan_id = Column(Integer, ForeignKey("transport_own_truck_challans.id"), nullable=True, index=True)
    trip_match_status = Column(String(30), default="NOT_APPLICABLE", nullable=False)  # MATCHED, UNASSIGNED, MULTIPLE, NOT_APPLICABLE
    candidate_trip_ids = Column(JSON, nullable=True)

    recharge_source = Column(String(40), nullable=True)  # COMPANY_BANK, COMPANY_CASH, EMPLOYEE_IMPREST, EMPLOYEE_OWN_POCKET, DRIVER_ADVANCE, DRIVER_OWN_POCKET, SUSPENSE, AUTO_BANK_MATCHED
    company_bank_account_id = Column(Integer, ForeignKey("company_bank_accounts.id"), nullable=True)
    bank_statement_line_id = Column(Integer, ForeignKey("accounts_bank_statement_lines.id"), nullable=True, index=True)
    employee_id = Column(Integer, ForeignKey("misc_employees.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    target_account_id = Column(Integer, ForeignKey("misc_accounts.id"), nullable=True)
    proof_attachment = Column(Text, nullable=True)
    payer_alias_key = Column(String(150), nullable=True)

    needs_review = Column(Boolean, default=False, nullable=False, index=True)
    review_question = Column(Text, nullable=True)
    review_resolved = Column(Boolean, default=False, nullable=False)
    review_resolution = Column(String(40), nullable=True)  # MAPPED, SUSPENSE, UNASSIGNED, PARKED

    status = Column(String(30), default="READY", nullable=False, index=True)  # READY, NEEDS_REVIEW, DUPLICATE_SKIPPED, ZERO_SKIPPED, POSTED, REVERSED
    duplicate_of_row_id = Column(Integer, nullable=True)
    alert_flags = Column(JSON, default=list, nullable=False)

    voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    reversal_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    fastag_expense_id = Column(Integer, ForeignKey("fleet_fastag_expenses.id"), nullable=True, index=True)
    suspense_cleared = Column(Boolean, default=False, nullable=False)
    suspense_cleared_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    batch = relationship("FastagImportBatch", back_populates="rows")
    company_vehicle = relationship("CompanyVehicle", foreign_keys=[company_vehicle_id], lazy="selectin")
    lr = relationship("LR", foreign_keys=[lr_id], lazy="selectin")
    employee = relationship("EmployeeMaster", foreign_keys=[employee_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    voucher = relationship("Voucher", foreign_keys=[voucher_id], lazy="selectin")


class FastagReimbursementClaim(TenantBase):
    """Reimbursement claim created exclusively from a verified FASTag recharge row, enforcing 1 claim/row and maker-checker."""
    __tablename__ = "fleet_fastag_reimbursement_claims"
    __table_args__ = (
        UniqueConstraint("issuing_office_id", "claim_number", name="uq_fastag_reimb_office_num"),
    )

    id = Column(Integer, primary_key=True, index=True)
    claim_number = Column(String(50), nullable=False, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    import_row_id = Column(Integer, ForeignKey("fleet_fastag_import_rows.id"), unique=True, nullable=False, index=True)
    batch_id = Column(Integer, ForeignKey("fleet_fastag_import_batches.id"), nullable=False, index=True)

    claimant_type = Column(String(20), nullable=False)  # EMPLOYEE or DRIVER
    employee_id = Column(Integer, ForeignKey("misc_employees.id"), nullable=True, index=True)
    driver_id = Column(Integer, ForeignKey("transport_drivers.id"), nullable=True, index=True)
    claimant_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    claim_date = Column(Date, default=date.today, nullable=False, index=True)
    recharge_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    imprest_deducted_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    payable_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    paid_amount = Column(Numeric(14, 2), default=0.00, nullable=False)
    proof_attachment = Column(Text, nullable=True)

    status = Column(String(30), default="PENDING_APPROVAL", nullable=False, index=True)  # PENDING_APPROVAL, APPROVED, PAID, REJECTED, REVERSED
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    accrual_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    repayment_voucher_id = Column(Integer, ForeignKey("accounts_vouchers.id"), nullable=True, index=True)
    repaid_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    repaid_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    import_row = relationship("FastagImportRow", foreign_keys=[import_row_id], lazy="selectin")
    employee = relationship("EmployeeMaster", foreign_keys=[employee_id], lazy="selectin")
    driver = relationship("Driver", foreign_keys=[driver_id], lazy="selectin")
    repayment_voucher = relationship("Voucher", foreign_keys=[repayment_voucher_id], lazy="selectin")


class FastagAuditLog(TenantBase):
    """Immutable audit log for parser profiles, mappings, question answers, batch posts, approvals, and undo reversals."""
    __tablename__ = "fleet_fastag_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    issuing_office_id = Column(Integer, ForeignKey("profile_branches.id"), nullable=True, index=True)
    entity_type = Column(String(40), nullable=False, index=True)
    entity_id = Column(Integer, nullable=False, index=True)
    action = Column(String(60), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_name = Column(String(255), nullable=True)
    before_state = Column(JSON, nullable=True)
    after_state = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)



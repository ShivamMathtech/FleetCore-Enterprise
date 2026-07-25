from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, model_validator


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(ORMModel):
    id: int
    organization_id: int
    branch_id: int | None
    full_name: str
    email: str
    phone: str
    role: str
    status: str
    verification_status: str
    is_active: bool
    created_at: datetime


class UserCreate(BaseModel):
    full_name: str
    email: str
    phone: str = ""
    password: str = Field(min_length=8)
    role: str
    branch_id: int | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
    permissions: list[str]


class BranchCreate(BaseModel):
    name: str
    city: str
    address: str = ""
    phone: str = ""


class BranchOut(ORMModel):
    id: int
    organization_id: int
    name: str
    city: str
    address: str
    phone: str
    status: str
    created_at: datetime


class CategoryCreate(BaseModel):
    name: str
    vehicle_type: str
    seats: int = 2
    base_daily_rate: float = 0
    deposit_amount: float = 0
    requires_special_licence: bool = False


class CategoryOut(ORMModel):
    id: int
    name: str
    vehicle_type: str
    seats: int
    base_daily_rate: float
    deposit_amount: float
    requires_special_licence: bool


class VehicleCreate(BaseModel):
    branch_id: int
    category_id: int
    registration_number: str
    make: str
    model: str
    year: int
    fuel_type: str = "petrol"
    transmission: str = "manual"
    daily_rate: float = 0
    odometer_km: float = 0
    fuel_or_charge_level: float = 100
    owner_id: int | None = None
    gps_enabled: bool = True


class VehicleUpdate(BaseModel):
    branch_id: int | None = None
    category_id: int | None = None
    status: str | None = None
    daily_rate: float | None = None
    odometer_km: float | None = None
    fuel_or_charge_level: float | None = None


class VehicleOut(ORMModel):
    id: int
    branch_id: int
    category_id: int
    owner_id: int | None
    registration_number: str
    make: str
    model: str
    year: int
    fuel_type: str
    transmission: str
    status: str
    odometer_km: float
    fuel_or_charge_level: float
    daily_rate: float
    gps_enabled: bool
    created_at: datetime


class BookingCreate(BaseModel):
    customer_id: int | None = None
    branch_id: int
    category_id: int
    rental_model: str = "self_drive"
    start_at: datetime
    end_at: datetime
    pickup_location: str
    return_location: str
    notes: str = ""

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at")
        return self


class BookingAction(BaseModel):
    action: str
    vehicle_id: int | None = None
    driver_id: int | None = None
    additional_amount: float = 0
    notes: str = ""


class BookingOut(ORMModel):
    id: int
    customer_id: int
    branch_id: int
    category_id: int
    vehicle_id: int | None
    driver_id: int | None
    rental_model: str
    start_at: datetime
    end_at: datetime
    pickup_location: str
    return_location: str
    status: str
    base_amount: float
    tax_amount: float
    deposit_amount: float
    additional_amount: float
    total_amount: float
    notes: str
    created_at: datetime


class PaymentCreate(BaseModel):
    booking_id: int
    payment_type: str = "rental"
    amount: float = Field(gt=0)
    method: str = "card"
    transaction_reference: str = ""


class PaymentOut(ORMModel):
    id: int
    booking_id: int
    payment_type: str
    amount: float
    method: str
    status: str
    transaction_reference: str
    created_at: datetime


class InspectionCreate(BaseModel):
    booking_id: int | None = None
    vehicle_id: int
    inspection_type: str
    odometer_km: float
    fuel_or_charge_level: float = Field(ge=0, le=100)
    condition_status: str = "good"
    damage_notes: str = ""
    checklist: dict[str, Any] = Field(default_factory=dict)


class InspectionOut(ORMModel):
    id: int
    booking_id: int | None
    vehicle_id: int
    inspector_id: int
    inspection_type: str
    odometer_km: float
    fuel_or_charge_level: float
    condition_status: str
    damage_notes: str
    checklist: dict[str, Any]
    created_at: datetime


class MaintenanceCreate(BaseModel):
    vehicle_id: int
    assigned_to_id: int | None = None
    title: str
    priority: str = "medium"
    description: str = ""
    estimated_cost: float = 0


class MaintenanceUpdate(BaseModel):
    status: str | None = None
    assigned_to_id: int | None = None
    actual_cost: float | None = None
    description: str | None = None


class MaintenanceOut(ORMModel):
    id: int
    vehicle_id: int
    assigned_to_id: int | None
    title: str
    priority: str
    status: str
    description: str
    estimated_cost: float
    actual_cost: float
    created_at: datetime


class SupportCreate(BaseModel):
    booking_id: int | None = None
    customer_id: int | None = None
    category: str = "general"
    priority: str = "medium"
    subject: str
    description: str


class SupportUpdate(BaseModel):
    status: str | None = None
    assigned_to_id: int | None = None
    priority: str | None = None


class SupportOut(ORMModel):
    id: int
    booking_id: int | None
    customer_id: int
    assigned_to_id: int | None
    category: str
    priority: str
    status: str
    subject: str
    description: str
    created_at: datetime


class OperationCreate(BaseModel):
    reference: str = ""
    title: str
    status: str = "active"
    owner_user_id: int | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class OperationUpdate(BaseModel):
    reference: str | None = None
    title: str | None = None
    status: str | None = None
    owner_user_id: int | None = None
    payload: dict[str, Any] | None = None


class OperationOut(ORMModel):
    id: int
    domain: str
    reference: str
    title: str
    status: str
    owner_user_id: int | None
    payload: dict[str, Any]
    created_at: datetime
    updated_at: datetime

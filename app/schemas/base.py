from typing import Optional, Any, Dict, List, Union
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel


class OrganizationBase(BaseModel):
    name: str


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationResponse(OrganizationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReservationBase(BaseModel):
    external_id: Optional[str] = None
    checkin_at: Optional[datetime] = None
    checkout_at: Optional[datetime] = None
    guests_countries: Optional[Union[Dict[str, Any], List[Any]]] = None
    guests_names: Optional[Union[Dict[str, Any], List[Any]]] = None
    scheduled_checkin_at: Optional[datetime] = None
    scheduled_checkout_at: Optional[datetime] = None
    stay_length_in_days: Optional[int] = None
    total_spend: Optional[Decimal] = None
    payment_method: Optional[str] = None
    guests_quantity: Optional[int] = None
    guests: Optional[Union[Dict[str, Any], List[Any]]] = None
    rooms: Optional[Union[Dict[str, Any], List[Any]]] = None
    raw_data: Optional[Union[Dict[str, Any], List[Any]]] = None


class ReservationCreate(ReservationBase):
    pass


class ReservationResponse(ReservationBase):
    id: int
    organization_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GuestBase(BaseModel):
    email: Optional[str] = None
    birth_date: Optional[date] = None
    external_id: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    is_checked_in: Optional[bool] = None
    is_checked_out: Optional[bool] = None
    is_card_swiped: Optional[bool] = None
    language: Optional[str] = None
    nationality: Optional[str] = None
    phone: Optional[str] = None
    documents: Optional[Union[Dict[str, Any], List[Any]]] = None
    raw_data: Optional[Union[Dict[str, Any], List[Any]]] = None


class GuestCreate(GuestBase):
    pass


class GuestResponse(GuestBase):
    id: int
    organization_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

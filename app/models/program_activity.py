from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    JSON,
    Numeric,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class ProgramActivity(Base):
    __tablename__ = "program_activities"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    program_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(255))
    description = Column(Text)
    duration_in_mins = Column(Integer)
    physical_intensity_level = Column(String(50))
    min_age_requirement = Column(Integer)
    max_group_size = Column(Integer)
    program_cost = Column(Numeric(10, 2))
    languages_offered = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")


class ProgramActivitySlot(Base):
    __tablename__ = "program_activities_slots"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    program_activity_id = Column(Integer, ForeignKey("program_activities.id"))
    program_activity_name = Column(String(255))
    scheduled_datetime = Column(DateTime(timezone=True), nullable=False)
    capacity = Column(Integer)
    booked = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")
    program_activity = relationship("ProgramActivity")


class ProgramActivityBooking(Base):
    __tablename__ = "program_activities_bookings"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    reservation_id = Column(Integer, ForeignKey("reservations.id"))
    guest_id = Column(Integer, ForeignKey("guests.id"))
    guest_name = Column(String(255))
    num_guests = Column(Integer)
    program_activity_id = Column(Integer, ForeignKey("program_activities.id"))
    program_activity_name = Column(String(255))
    booking_datetime = Column(DateTime(timezone=True))
    booking_cost = Column(Numeric(10, 2))
    payment_status = Column(String(50))
    booking_status = Column(String(50))
    guest_review = Column(Text)
    guest_sentiment_score = Column(Numeric(4, 3))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")
    reservation = relationship("Reservation")
    guest = relationship("Guest")
    program_activity = relationship("ProgramActivity")

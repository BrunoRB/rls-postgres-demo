from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    external_id = Column(String(255), unique=True)
    checkin_at = Column(DateTime(timezone=True))
    checkout_at = Column(DateTime(timezone=True))
    guests_countries = Column(JSON)
    guests_names = Column(JSON)
    scheduled_checkin_at = Column(DateTime(timezone=True))
    scheduled_checkout_at = Column(DateTime(timezone=True))
    stay_length_in_days = Column(Integer)
    total_spend = Column(Numeric(12, 2))
    payment_method = Column(String(50))
    guests_quantity = Column(Integer)
    guests = Column(JSON)
    rooms = Column(JSON)
    raw_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")

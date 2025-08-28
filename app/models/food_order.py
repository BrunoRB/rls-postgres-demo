from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class FoodBeverageOrder(Base):
    __tablename__ = "food_beverages_orders"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    reservation_id = Column(Integer, ForeignKey("reservations.id"))
    guest_id = Column(Integer, ForeignKey("guests.id"))
    guest_name = Column(String(255))
    item_name = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)
    total_value = Column(Numeric(10, 2), nullable=False)
    ordered_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization")
    reservation = relationship("Reservation")
    guest = relationship("Guest")

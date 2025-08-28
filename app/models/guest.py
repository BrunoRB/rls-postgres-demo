from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    JSON,
    Boolean,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class Guest(Base):
    __tablename__ = "guests"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    email = Column(String(255))
    birth_date = Column(Date)
    external_id = Column(String(255), unique=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    gender = Column(String(10))
    is_checked_in = Column(Boolean)
    is_checked_out = Column(Boolean)
    is_card_swiped = Column(Boolean)
    language = Column(String(255))
    nationality = Column(String(255))
    phone = Column(String(255))
    documents = Column(JSON)
    raw_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")

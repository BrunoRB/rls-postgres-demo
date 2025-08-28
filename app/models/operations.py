from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    JSON,
    Boolean,
    Numeric,
    Text,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class Space(Base):
    __tablename__ = "spaces"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    external_id = Column(String(255), unique=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50))
    is_active = Column(Boolean)
    descriptions = Column(JSON)
    lock_details = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")


class Rate(Base):
    __tablename__ = "rates"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    external_id = Column(String(255), unique=True)
    name = Column(String(255), nullable=False)
    is_active = Column(Boolean)
    is_enabled = Column(Boolean)
    is_public = Column(Boolean)
    type = Column(String(50))
    pricing = Column(JSON)
    raw_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    product_uuid = Column(String(255), unique=True, nullable=False)
    product_code = Column(String(255))
    count = Column(Integer, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization = relationship("Organization")


class InventoryOutboundLog(Base):
    __tablename__ = "inventory_outbound_logs"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    product_uuid = Column(String(255), ForeignKey("inventory.product_uuid"))
    logged_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization")
    inventory = relationship("Inventory")


class DepartmentActivityLog(Base):
    __tablename__ = "department_activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String(255))
    user_name = Column(String(255))
    department = Column(String(255))
    task = Column(String(255))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization")

from sqlalchemy import String, Boolean, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime
from app.models.base import TimeStampedModel

class Role(TimeStampedModel):
    __tablename__ = "roles"
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) # owner, admin, staff, customer
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

class User(TimeStampedModel):
    __tablename__ = "users"
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active") # active, inactive, suspended
    role: Mapped[str] = mapped_column(String(50), default="customer") # owner, admin, staff, customer
    
    customer_profile: Mapped[Optional["Customer"]] = relationship("Customer", back_populates="user", uselist=False)
    staff_profile: Mapped[Optional["Staff"]] = relationship("Staff", back_populates="user", uselist=False)

class Customer(TimeStampedModel):
    __tablename__ = "customers"
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    emergency_contact: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    user: Mapped["User"] = relationship("User", back_populates="customer_profile")

class Staff(TimeStampedModel):
    __tablename__ = "staff"
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    employee_code: Mapped[str] = mapped_column(String(50), unique=True)
    designation: Mapped[str] = mapped_column(String(100), default="Photographer")
    specialization: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    joining_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    user: Mapped["User"] = relationship("User", back_populates="staff_profile")

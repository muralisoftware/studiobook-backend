from sqlalchemy import String, Float, Integer, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime
from app.models.base import TimeStampedModel

class Booking(TimeStampedModel):
    __tablename__ = "bookings"
    booking_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False) # e.g. SB-2026-001
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customers.id"))
    resource_id: Mapped[str] = mapped_column(String(36), ForeignKey("studio_resources.id"))
    package_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("packages.id"), nullable=True)
    
    booking_date: Mapped[str] = mapped_column(String(10), index=True) # YYYY-MM-DD
    start_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    booking_type: Mapped[str] = mapped_column(String(30)) # full_day, half_day_morning, half_day_evening, hourly
    
    # Financials
    package_price: Mapped[float] = mapped_column(Float, default=0.0)
    additional_price: Mapped[float] = mapped_column(Float, default=0.0)
    discount_amount: Mapped[float] = mapped_column(Float, default=0.0)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    advance_required: Mapped[float] = mapped_column(Float, default=0.0)
    advance_paid: Mapped[float] = mapped_column(Float, default=0.0)
    balance_amount: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Statuses
    # pending_payment, confirmed, in_progress, completed, cancelled, rescheduled
    status: Mapped[str] = mapped_column(String(30), default="pending_payment", index=True)
    payment_status: Mapped[str] = mapped_column(String(30), default="unpaid") # unpaid, advance_paid, fully_paid
    
    customer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    admin_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationships
    customer: Mapped["Customer"] = relationship("Customer")
    package: Mapped[Optional["Package"]] = relationship("Package")
    resource: Mapped["StudioResource"] = relationship("StudioResource")
    payments: Mapped[List["Payment"]] = relationship("Payment", back_populates="booking", cascade="all, delete-orphan")
    assignments: Mapped[List["StaffAssignment"]] = relationship("StaffAssignment", back_populates="booking", cascade="all, delete-orphan")
    gallery: Mapped[Optional["PhotoGallery"]] = relationship("PhotoGallery", back_populates="booking", uselist=False)

class BookingHold(TimeStampedModel):
    __tablename__ = "booking_holds"
    resource_id: Mapped[str] = mapped_column(String(36), ForeignKey("studio_resources.id"))
    booking_date: Mapped[str] = mapped_column(String(10), index=True)
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    customer_email: Mapped[str] = mapped_column(String(150))
    status: Mapped[str] = mapped_column(String(20), default="active") # active, converted, expired

class StaffAssignment(TimeStampedModel):
    __tablename__ = "staff_assignments"
    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id", ondelete="CASCADE"))
    staff_id: Mapped[str] = mapped_column(String(36), ForeignKey("staff.id", ondelete="CASCADE"))
    assignment_role: Mapped[str] = mapped_column(String(50), default="Lead Photographer")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    booking: Mapped["Booking"] = relationship("Booking", back_populates="assignments")
    staff: Mapped["Staff"] = relationship("Staff")

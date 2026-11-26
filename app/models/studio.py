from sqlalchemy import String, Boolean, Text, Time, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional
from datetime import time, datetime
from app.models.base import TimeStampedModel

class StudioProfile(TimeStampedModel):
    __tablename__ = "studio_profile"
    name: Mapped[str] = mapped_column(String(150), default="StudioBook Photography")
    tagline: Mapped[Optional[str]] = mapped_column(String(255), default="High-End Editorial, Commercial & Portrait Studio")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, default="12 Avenue Montaigne, 75008 Paris / City Center Studio")
    phone: Mapped[Optional[str]] = mapped_column(String(30), default="+33 1 42 68 55 00")
    email: Mapped[Optional[str]] = mapped_column(String(150), default="contact@studiobook.com")
    logo_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="₹")
    tax_percent: Mapped[int] = mapped_column(Integer, default=18)
    advance_percent: Mapped[int] = mapped_column(Integer, default=30) # Default advance 30%

class StudioResource(TimeStampedModel):
    __tablename__ = "studio_resources"
    name: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. Main Studio A, Cyc Wall Room B
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, default=15)
    hourly_rate: Mapped[float] = mapped_column(default=1500.0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class BusinessHour(TimeStampedModel):
    __tablename__ = "business_hours"
    weekday: Mapped[int] = mapped_column(Integer) # 0=Monday, 6=Sunday
    weekday_name: Mapped[str] = mapped_column(String(15))
    opening_time: Mapped[str] = mapped_column(String(8), default="09:00:00")
    closing_time: Mapped[str] = mapped_column(String(8), default="19:00:00")
    is_closed: Mapped[bool] = mapped_column(Boolean, default=False)

class BlockedDate(TimeStampedModel):
    __tablename__ = "blocked_dates"
    resource_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True) # None = all resources
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    reason: Mapped[str] = mapped_column(String(255), default="Maintenance / Holiday")

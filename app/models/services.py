from sqlalchemy import String, Boolean, Text, Float, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from app.models.base import TimeStampedModel

class ServiceCategory(TimeStampedModel):
    __tablename__ = "service_categories"
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    icon: Mapped[Optional[str]] = mapped_column(String(50), default="Camera")
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    
    services: Mapped[List["Service"]] = relationship("Service", back_populates="category")

class Service(TimeStampedModel):
    __tablename__ = "services"
    category_id: Mapped[str] = mapped_column(String(36), ForeignKey("service_categories.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    base_price: Mapped[float] = mapped_column(Float, default=5000.0)
    status: Mapped[str] = mapped_column(String(20), default="active")
    
    category: Mapped["ServiceCategory"] = relationship("ServiceCategory", back_populates="services")
    packages: Mapped[List["Package"]] = relationship("Package", back_populates="service")

class Package(TimeStampedModel):
    __tablename__ = "packages"
    service_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("services.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    subtitle: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    duration_hours: Mapped[float] = mapped_column(Float, default=2.0)
    booking_type: Mapped[str] = mapped_column(String(20), default="hourly") # full_day, half_day, hourly
    edited_photos_count: Mapped[int] = mapped_column(Integer, default=20)
    raw_photos_included: Mapped[bool] = mapped_column(Boolean, default=True)
    popular: Mapped[bool] = mapped_column(Boolean, default=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    service: Mapped[Optional["Service"]] = relationship("Service", back_populates="packages")
    features: Mapped[List["PackageFeature"]] = relationship("PackageFeature", back_populates="package", cascade="all, delete-orphan")

class PackageFeature(TimeStampedModel):
    __tablename__ = "package_features"
    package_id: Mapped[str] = mapped_column(String(36), ForeignKey("packages.id", ondelete="CASCADE"))
    feature_text: Mapped[str] = mapped_column(String(255), nullable=False)
    
    package: Mapped["Package"] = relationship("Package", back_populates="features")

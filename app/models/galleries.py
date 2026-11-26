from sqlalchemy import String, Integer, ForeignKey, Text, DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime
from app.models.base import TimeStampedModel

class PhotoGallery(TimeStampedModel):
    __tablename__ = "photo_galleries"
    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id", ondelete="CASCADE"), unique=True)
    title: Mapped[str] = mapped_column(String(150), default="Photoshoot Gallery")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    access_token: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_published: Mapped[bool] = mapped_column(default=True)
    download_allowed: Mapped[bool] = mapped_column(default=True)
    
    booking: Mapped["Booking"] = relationship("Booking", back_populates="gallery")
    images: Mapped[List["GalleryImage"]] = relationship("GalleryImage", back_populates="gallery", cascade="all, delete-orphan")

class GalleryImage(TimeStampedModel):
    __tablename__ = "gallery_images"
    gallery_id: Mapped[str] = mapped_column(String(36), ForeignKey("photo_galleries.id", ondelete="CASCADE"))
    image_url: Mapped[str] = mapped_column(String(255), nullable=False)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    title: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    is_featured: Mapped[bool] = mapped_column(default=False)
    file_size_kb: Mapped[int] = mapped_column(Integer, default=0)
    
    gallery: Mapped["PhotoGallery"] = relationship("PhotoGallery", back_populates="images")

class Review(TimeStampedModel):
    __tablename__ = "reviews"
    customer_id: Mapped[str] = mapped_column(String(36), ForeignKey("customers.id"))
    customer_name: Mapped[str] = mapped_column(String(100))
    rating: Mapped[float] = mapped_column(Float, default=5.0)
    comments: Mapped[str] = mapped_column(Text, nullable=False)
    is_public: Mapped[bool] = mapped_column(default=True)

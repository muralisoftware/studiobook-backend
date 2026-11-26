from pydantic import BaseModel
from typing import Optional, List

class PackageFeatureOut(BaseModel):
    feature_text: str

    class Config:
        from_attributes = True

class PackageOut(BaseModel):
    id: str
    name: str
    slug: str
    subtitle: Optional[str] = None
    description: Optional[str] = None
    price: float
    duration_hours: float
    booking_type: str
    edited_photos_count: int
    raw_photos_included: bool
    popular: bool
    features: List[PackageFeatureOut] = []

    class Config:
        from_attributes = True

class ServiceOut(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str] = None
    base_price: float
    packages: List[PackageOut] = []

    class Config:
        from_attributes = True

class ServiceCategoryOut(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = "Camera"
    services: List[ServiceOut] = []

    class Config:
        from_attributes = True

class StudioProfileOut(BaseModel):
    name: str
    tagline: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    currency: str
    tax_percent: int
    advance_percent: int

    class Config:
        from_attributes = True

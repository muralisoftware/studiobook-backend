from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class SlotCheckRequest(BaseModel):
    resource_id: Optional[str] = None
    booking_date: str # YYYY-MM-DD
    booking_type: str # full_day, half_day_morning, half_day_evening, hourly
    start_hour: Optional[int] = None # e.g. 10 for 10:00

class SlotHoldRequest(BaseModel):
    resource_id: str
    booking_date: str
    start_at: datetime
    end_at: datetime
    customer_email: EmailStr

class CreateBookingRequest(BaseModel):
    resource_id: str
    package_id: Optional[str] = None
    booking_date: str # YYYY-MM-DD
    start_at: datetime
    end_at: datetime
    booking_type: str # full_day, half_day_morning, half_day_evening, hourly
    
    customer_name: str
    customer_email: EmailStr
    customer_phone: Optional[str] = None
    customer_address: Optional[str] = None
    customer_notes: Optional[str] = None
    
    total_amount: float
    advance_amount: float
    payment_method: str = "razorpay" # razorpay, cash, upi

class BookingStatusUpdateRequest(BaseModel):
    status: str
    reason: Optional[str] = None

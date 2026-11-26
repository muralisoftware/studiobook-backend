from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime, time, timedelta

from app.core.database import get_db
from app.models import (
    StudioProfile, StudioResource, BusinessHour, BlockedDate,
    ServiceCategory, Service, Package, Booking, BookingHold, Enquiry
)
from app.schemas.studio import StudioProfileOut, ServiceCategoryOut, PackageOut

router = APIRouter(prefix="/public", tags=["Public Website"])

@router.get("/studio")
async def get_studio_info(db: AsyncSession = Depends(get_db)):
    profile_res = await db.execute(select(StudioProfile))
    profile = profile_res.scalars().first()
    
    resources_res = await db.execute(select(StudioResource).where(StudioResource.active == True))
    resources = resources_res.scalars().all()
    
    hours_res = await db.execute(select(BusinessHour).order_by(BusinessHour.weekday))
    hours = hours_res.scalars().all()
    
    return {
        "profile": profile,
        "resources": resources,
        "hours": hours
    }

@router.get("/categories", response_model=List[ServiceCategoryOut])
async def get_service_categories(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ServiceCategory)
        .options(
            selectinload(ServiceCategory.services)
            .selectinload(Service.packages)
            .selectinload(Package.features)
        )
        .order_by(ServiceCategory.display_order)
    )
    return result.scalars().all()

@router.get("/packages", response_model=List[PackageOut])
async def get_packages(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Package)
        .options(selectinload(Package.features))
        .where(Package.active == True)
    )
    return result.scalars().all()

@router.get("/availability")
async def check_availability(
    booking_date: str = Query(..., description="Date in YYYY-MM-DD format"),
    resource_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Checks slot availability for a given date.
    Returns:
    - Business hours for that day
    - Confirmed bookings on that day
    - Active unexpired holds
    - Slot status: full_day available, half_day morning/evening available, hourly slots available.
    """
    try:
        dt = datetime.strptime(booking_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
        
    weekday = dt.weekday()
    
    # 1. Check business hours
    bh_res = await db.execute(select(BusinessHour).where(BusinessHour.weekday == weekday))
    bh = bh_res.scalars().first()
    if not bh or bh.is_closed:
        return {
            "date": booking_date,
            "is_open": False,
            "reason": "Studio is closed on this day",
            "available_slots": []
        }
        
    # 2. Check blocked dates
    day_start = datetime.combine(dt.date(), time(0, 0, 0))
    day_end = datetime.combine(dt.date(), time(23, 59, 59))
    
    blocked_res = await db.execute(
        select(BlockedDate).where(
            and_(
                BlockedDate.start_at <= day_end,
                BlockedDate.end_at >= day_start
            )
        )
    )
    if blocked_res.scalars().first():
        return {
            "date": booking_date,
            "is_open": False,
            "reason": "Studio is reserved / blocked for maintenance or private session",
            "available_slots": []
        }

    # 3. Query existing active bookings for this date
    booking_query = select(Booking).where(
        and_(
            Booking.booking_date == booking_date,
            Booking.status.in_(["pending_payment", "confirmed", "in_progress"])
        )
    )
    if resource_id:
        booking_query = booking_query.where(Booking.resource_id == resource_id)
    booking_res = await db.execute(booking_query)
    existing_bookings = booking_res.scalars().all()

    # 4. Query active slot holds (expires_at > now)
    now = datetime.utcnow()
    hold_query = select(BookingHold).where(
        and_(
            BookingHold.booking_date == booking_date,
            BookingHold.expires_at > now,
            BookingHold.status == "active"
        )
    )
    if resource_id:
        hold_query = hold_query.where(BookingHold.resource_id == resource_id)
    hold_res = await db.execute(hold_query)
    active_holds = hold_res.scalars().all()

    # Determine full-day, half-day, and hourly slot availability
    has_full_day = any(b.booking_type == "full_day" for b in existing_bookings)
    has_morning = any(b.booking_type == "half_day_morning" or (b.start_at.hour < 13 and b.end_at.hour > 9) for b in existing_bookings)
    has_evening = any(b.booking_type == "half_day_evening" or (b.start_at.hour >= 13) for b in existing_bookings)

    # Hourly slots from 09:00 to 19:00
    hourly_slots = []
    for h in range(9, 18):
        slot_start = datetime.combine(dt.date(), time(h, 0, 0))
        slot_end = datetime.combine(dt.date(), time(h + 1, 0, 0))
        
        # Check collision with bookings or holds
        is_booked = any(
            (b.start_at < slot_end and b.end_at > slot_start) for b in existing_bookings
        )
        is_held = any(
            (hld.start_at < slot_end and hld.end_at > slot_start) for hld in active_holds
        )
        
        hourly_slots.append({
            "hour": h,
            "time_label": f"{h:02d}:00 – {h+1:02d}:00",
            "available": not (is_booked or is_held or has_full_day)
        })

    return {
        "date": booking_date,
        "is_open": True,
        "full_day_available": not (has_full_day or has_morning or has_evening or len(existing_bookings) > 0),
        "half_day_morning_available": not (has_full_day or has_morning),
        "half_day_evening_available": not (has_full_day or has_evening),
        "hourly_slots": hourly_slots
    }

@router.post("/enquiries")
async def submit_enquiry(
    name: str,
    email: str,
    message: str,
    phone: Optional[str] = None,
    service_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    enquiry = Enquiry(
        name=name,
        email=email,
        phone=phone,
        service_type=service_type,
        message=message
    )
    db.add(enquiry)
    await db.commit()
    return {"status": "success", "message": "Enquiry submitted successfully. Our studio manager will contact you shortly."}

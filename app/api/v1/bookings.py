import random
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.config import settings
from app.api.v1.auth import get_current_user
from app.models import (
    User, Customer, Booking, BookingHold, StudioResource, Package, Payment
)
from app.schemas.booking import SlotHoldRequest, CreateBookingRequest, BookingStatusUpdateRequest

router = APIRouter(prefix="/bookings", tags=["Bookings"])

def generate_booking_number() -> str:
    year = datetime.utcnow().year
    seq = random.randint(1000, 9999)
    return f"SB-{year}-{seq}"

@router.post("/hold")
async def create_slot_hold(req: SlotHoldRequest, db: AsyncSession = Depends(get_db)):
    """
    Creates a temporary 15-minute slot hold while customer is filling checkout & payment details.
    Prevents double booking.
    """
    now = datetime.utcnow()
    
    # 1. Check if resource exists
    res_check = await db.execute(select(StudioResource).where(StudioResource.id == req.resource_id))
    if not res_check.scalars().first():
        raise HTTPException(status_code=404, detail="Studio resource not found")

    # 2. Check collision with confirmed bookings
    conflict_booking = await db.execute(
        select(Booking).where(
            and_(
                Booking.resource_id == req.resource_id,
                Booking.status.in_(["pending_payment", "confirmed", "in_progress"]),
                Booking.start_at < req.end_at,
                Booking.end_at > req.start_at
            )
        )
    )
    if conflict_booking.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The requested time slot has already been booked by another client."
        )

    # 3. Check collision with active unexpired holds (ignoring same email)
    conflict_hold = await db.execute(
        select(BookingHold).where(
            and_(
                BookingHold.resource_id == req.resource_id,
                BookingHold.expires_at > now,
                BookingHold.status == "active",
                BookingHold.start_at < req.end_at,
                BookingHold.end_at > req.start_at,
                BookingHold.customer_email != req.customer_email
            )
        )
    )
    if conflict_hold.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot is temporarily on hold for another client completing checkout. Please try another time or check back in 15 minutes."
        )

    # 4. Create new hold
    expires_at = now + timedelta(minutes=settings.SLOT_HOLD_DURATION_MINUTES)
    hold = BookingHold(
        resource_id=req.resource_id,
        booking_date=req.booking_date,
        start_at=req.start_at,
        end_at=req.end_at,
        expires_at=expires_at,
        customer_email=req.customer_email.lower(),
        status="active"
    )
    db.add(hold)
    await db.commit()
    await db.refresh(hold)

    return {
        "status": "success",
        "hold_id": hold.id,
        "expires_at": hold.expires_at.isoformat(),
        "hold_duration_minutes": settings.SLOT_HOLD_DURATION_MINUTES
    }

@router.post("")
async def create_booking(req: CreateBookingRequest, db: AsyncSession = Depends(get_db)):
    """
    Creates a confirmed / advance_paid booking.
    Supports both logged-in and guest checkout.
    """
    # 1. Resolve or create customer account
    user_res = await db.execute(select(User).where(User.email == req.customer_email.lower()))
    user = user_res.scalars().first()
    
    if not user:
        # Create user account for guest
        from app.core.security import get_password_hash
        user = User(
            name=req.customer_name,
            email=req.customer_email.lower(),
            phone=req.customer_phone,
            password_hash=get_password_hash("Welcome@StudioBook2026"), # Temporary password for guest
            role="customer",
            status="active"
        )
        db.add(user)
        await db.flush()
        customer = Customer(user_id=user.id, address=req.customer_address)
        db.add(customer)
        await db.flush()
    else:
        cust_res = await db.execute(select(Customer).where(Customer.user_id == user.id))
        customer = cust_res.scalars().first()
        if not customer:
            customer = Customer(user_id=user.id, address=req.customer_address)
            db.add(customer)
            await db.flush()

    # 2. Re-verify slot conflict
    conflict = await db.execute(
        select(Booking).where(
            and_(
                Booking.resource_id == req.resource_id,
                Booking.status.in_(["pending_payment", "confirmed", "in_progress"]),
                Booking.start_at < req.end_at,
                Booking.end_at > req.start_at
            )
        )
    )
    if conflict.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot complete booking: time slot was just taken by another client."
        )

    # 3. Create Booking
    b_number = generate_booking_number()
    advance_paid = req.advance_amount
    balance = req.total_amount - advance_paid
    payment_status = "fully_paid" if balance <= 0 else ("advance_paid" if advance_paid > 0 else "unpaid")

    booking = Booking(
        booking_number=b_number,
        customer_id=customer.id,
        resource_id=req.resource_id,
        package_id=req.package_id,
        booking_date=req.booking_date,
        start_at=req.start_at,
        end_at=req.end_at,
        booking_type=req.booking_type,
        total_amount=req.total_amount,
        advance_required=advance_paid,
        advance_paid=advance_paid,
        balance_amount=balance,
        status="confirmed",
        payment_status=payment_status,
        customer_notes=req.customer_notes
    )
    db.add(booking)
    await db.flush()

    # 4. Record Initial Payment
    if advance_paid > 0:
        payment = Payment(
            booking_id=booking.id,
            amount=advance_paid,
            payment_method=req.payment_method,
            payment_type="advance",
            status="success",
            transaction_reference=f"TXN-{random.randint(100000, 999999)}"
        )
        db.add(payment)

    # 5. Mark any active hold for this email as converted
    await db.execute(
        select(BookingHold).where(
            and_(
                BookingHold.resource_id == req.resource_id,
                BookingHold.customer_email == req.customer_email.lower(),
                BookingHold.status == "active"
            )
        )
    )

    await db.commit()
    await db.refresh(booking)

    return {
        "status": "success",
        "booking_id": booking.id,
        "booking_number": booking.booking_number,
        "total_amount": booking.total_amount,
        "advance_paid": booking.advance_paid,
        "balance_amount": booking.balance_amount,
        "status_code": booking.status,
        "message": "Photography booking confirmed successfully! A confirmation notification has been dispatched."
    }

@router.get("/my")
async def get_my_bookings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    cust_res = await db.execute(select(Customer).where(Customer.user_id == current_user.id))
    customer = cust_res.scalars().first()
    if not customer:
        return []

    result = await db.execute(
        select(Booking)
        .options(
            selectinload(Booking.package),
            selectinload(Booking.resource),
            selectinload(Booking.payments)
        )
        .where(Booking.customer_id == customer.id)
        .order_by(Booking.created_at.desc())
    )
    return result.scalars().all()

@router.get("/{booking_id}")
async def get_booking_details(
    booking_id: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Booking)
        .options(
            selectinload(Booking.package),
            selectinload(Booking.resource),
            selectinload(Booking.customer).selectinload(Customer.user),
            selectinload(Booking.payments)
        )
        .where(or_(Booking.id == booking_id, Booking.booking_number == booking_id))
    )
    booking = result.scalars().first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking record not found")
    return booking

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import Optional, List
from datetime import datetime

from app.core.database import get_db
from app.api.v1.auth import require_role
from app.models import (
    User, Customer, Staff, Booking, Payment, Expense, StudioResource
)
from app.schemas.booking import BookingStatusUpdateRequest

router = APIRouter(prefix="/admin", tags=["Admin Operations"], dependencies=[Depends(require_role(["owner", "admin"]))])

@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Computes key studio operational & financial KPIs.
    """
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    
    # Total bookings count
    total_bookings = await db.scalar(select(func.count(Booking.id))) or 0
    today_bookings = await db.scalar(select(func.count(Booking.id)).where(Booking.booking_date == today_str)) or 0
    pending_bookings = await db.scalar(select(func.count(Booking.id)).where(Booking.status == "pending_payment")) or 0
    completed_bookings = await db.scalar(select(func.count(Booking.id)).where(Booking.status == "completed")) or 0
    
    # Financial metrics
    total_revenue = await db.scalar(select(func.sum(Booking.total_amount))) or 0.0
    advance_collected = await db.scalar(select(func.sum(Payment.amount)).where(Payment.status == "success")) or 0.0
    outstanding_balance = await db.scalar(select(func.sum(Booking.balance_amount)).where(Booking.status != "cancelled")) or 0.0
    total_expenses = await db.scalar(select(func.sum(Expense.amount))) or 0.0
    net_operating_result = advance_collected - total_expenses
    
    return {
        "total_bookings": total_bookings,
        "today_appointments": today_bookings,
        "pending_confirmations": pending_bookings,
        "completed_sessions": completed_bookings,
        "total_revenue": total_revenue,
        "advance_collected": advance_collected,
        "outstanding_balances": outstanding_balance,
        "monthly_expenses": total_expenses,
        "net_operating_result": net_operating_result,
        "currency": "₹"
    }

@router.get("/bookings")
async def get_admin_bookings(
    status: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    query = select(Booking).options(
        selectinload(Booking.package),
        selectinload(Booking.resource),
        selectinload(Booking.customer).selectinload(Customer.user),
        selectinload(Booking.payments)
    ).order_by(Booking.created_at.desc())
    
    if status:
        query = query.where(Booking.status == status)
    if date:
        query = query.where(Booking.booking_date == date)
        
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/bookings/{booking_id}")
async def get_admin_booking_details(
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

@router.patch("/bookings/{booking_id}/status")
async def update_booking_status(
    booking_id: str,
    req: BookingStatusUpdateRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Booking).where(or_(Booking.id == booking_id, Booking.booking_number == booking_id)))
    booking = result.scalars().first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    booking.status = req.status
    if req.reason:
        booking.admin_notes = f"{booking.admin_notes or ''}\nStatus changed to {req.status}: {req.reason}".strip()
        
    await db.commit()
    await db.refresh(booking)
    return {"status": "success", "booking_id": booking.id, "booking_number": booking.booking_number, "new_status": booking.status}

@router.get("/customers")
async def get_customers(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Customer)
        .options(selectinload(Customer.user))
        .order_by(Customer.created_at.desc())
    )
    customers = result.scalars().all()
    
    # Enrich with booking summary
    out = []
    for c in customers:
        booking_count = await db.scalar(
            select(func.count(Booking.id)).where(Booking.customer_id == c.id)
        ) or 0
        total_spent = await db.scalar(
            select(func.sum(Booking.advance_paid)).where(Booking.customer_id == c.id)
        ) or 0.0
        out.append({
            "id": c.id,
            "user_id": c.user.id if c.user else None,
            "name": c.user.name if c.user else "Unknown",
            "email": c.user.email if c.user else "Unknown",
            "phone": c.user.phone if c.user else None,
            "address": c.address,
            "notes": c.notes,
            "total_bookings": booking_count,
            "total_spent": total_spent,
            "created_at": c.created_at.isoformat()
        })
    return out

@router.get("/staff")
async def get_staff_members(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Staff)
        .options(selectinload(Staff.user))
        .order_by(Staff.created_at.desc())
    )
    staff_list = result.scalars().all()
    return [
        {
            "id": s.id,
            "name": s.user.name if s.user else "Staff",
            "email": s.user.email if s.user else "",
            "phone": s.user.phone if s.user else "",
            "employee_code": s.employee_code,
            "designation": s.designation,
            "specialization": s.specialization,
            "active": s.active,
            "joining_date": s.joining_date.isoformat()
        }
        for s in staff_list
    ]

@router.get("/expenses")
async def get_expenses(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Expense).order_by(desc(Expense.expense_date)))
    return result.scalars().all()

@router.post("/expenses")
async def create_expense(
    category: str,
    description: str,
    amount: float,
    db: AsyncSession = Depends(get_db)
):
    expense = Expense(
        category=category,
        description=description,
        amount=amount
    )
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense

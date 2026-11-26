from sqlalchemy import String, Float, ForeignKey, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
from datetime import datetime
from app.models.base import TimeStampedModel

class Payment(TimeStampedModel):
    __tablename__ = "payments"
    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id", ondelete="CASCADE"))
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    payment_method: Mapped[str] = mapped_column(String(50), default="razorpay") # razorpay, cash, upi, bank_transfer
    payment_type: Mapped[str] = mapped_column(String(30), default="advance") # advance, partial, full_settlement
    status: Mapped[str] = mapped_column(String(30), default="success") # pending, success, failed, refunded
    
    transaction_reference: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    gateway_order_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    gateway_payment_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    booking: Mapped["Booking"] = relationship("Booking", back_populates="payments")

class Invoice(TimeStampedModel):
    __tablename__ = "invoices"
    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id", ondelete="CASCADE"))
    invoice_number: Mapped[str] = mapped_column(String(50), unique=True, index=True) # e.g. INV-2026-001
    subtotal: Mapped[float] = mapped_column(Float, default=0.0)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float, default=0.0)
    amount_paid: Mapped[float] = mapped_column(Float, default=0.0)
    balance_due: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="issued") # issued, paid, cancelled
    pdf_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

class ExpenseCategory(TimeStampedModel):
    __tablename__ = "expense_categories"
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

class Expense(TimeStampedModel):
    __tablename__ = "expenses"
    category: Mapped[str] = mapped_column(String(100), default="Equipment")
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    expense_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    recorded_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    receipt_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

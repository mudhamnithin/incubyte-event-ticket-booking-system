from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user")

class Event(Base):
    __tablename__ = "events"
    __table_args__ = (CheckConstraint("seats_available >= 0", name="ck_event_seats_nonnegative"),)
    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(40), unique=True, index=True, nullable=False)
    name = Column(String(160), nullable=False)
    venue = Column(String(160), nullable=False)
    category = Column(String(80), nullable=False)
    starts_at = Column(DateTime, nullable=False)
    ticket_price = Column(Float, nullable=False)
    seats_available = Column(Integer, nullable=False)

class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (CheckConstraint("ticket_count >= 1", name="ck_booking_ticket_count_positive"),)
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)
    ticket_count = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)
    booked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), default="confirmed", nullable=False)
    event = relationship("Event")

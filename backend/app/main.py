import os
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import Base, engine, get_db, SessionLocal
from .models import User, Event, Booking
from .schemas import RegisterIn, LoginIn, EventIn, EventUpdate, TicketRequest
from .security import hash_password, verify_password, create_access_token, decode_token

Base.metadata.create_all(bind=engine)
app = FastAPI(title="EventSphere Ticket Booking API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def as_utc_naive(value: datetime) -> datetime:
    if value.tzinfo:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value

def seed_admin():
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not email or not password:
        return
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email.lower()).first()
        if not user:
            db.add(User(name="EventSphere Admin", email=email.lower(),
                        password_hash=hash_password(password), role="admin"))
            db.commit()
    finally:
        db.close()

seed_admin()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(401, "Invalid or expired access token")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(401, "User no longer exists")
    return user

def get_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Administrator permission required")
    return user

@app.get("/")
def root():
    return {"service": "EventSphere API", "status": "running"}

@app.post("/api/auth/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = str(data.email).lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "Email is already registered")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password), role="user")
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(data.email).lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_access_token(user.id, user.role), "token_type": "bearer",
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.get("/api/events")
def list_events(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    return db.query(Event).filter(Event.starts_at > now).order_by(Event.starts_at).all()

@app.get("/api/events/search")
def search_events(name: Optional[str] = None, venue: Optional[str] = None,
                  category: Optional[str] = None, date_from: Optional[datetime] = None,
                  date_to: Optional[datetime] = None, min_price: Optional[float] = None,
                  max_price: Optional[float] = None, db: Session = Depends(get_db)):
    q = db.query(Event).filter(Event.starts_at > datetime.utcnow())
    if name: q = q.filter(Event.name.ilike(f"%{name}%"))
    if venue: q = q.filter(Event.venue.ilike(f"%{venue}%"))
    if category: q = q.filter(Event.category.ilike(f"%{category}%"))
    if date_from: q = q.filter(Event.starts_at >= as_utc_naive(date_from))
    if date_to: q = q.filter(Event.starts_at <= as_utc_naive(date_to))
    if min_price is not None: q = q.filter(Event.ticket_price >= min_price)
    if max_price is not None: q = q.filter(Event.ticket_price <= max_price)
    return q.order_by(Event.starts_at).all()

@app.post("/api/events", status_code=201)
def create_event(data: EventIn, admin: User = Depends(get_admin), db: Session = Depends(get_db)):
    if as_utc_naive(data.starts_at) <= datetime.utcnow():
        raise HTTPException(400, "Event must be in the future")
    event = Event(**{**data.model_dump(), "starts_at": as_utc_naive(data.starts_at)})
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")
    db.refresh(event)
    return event

@app.put("/api/events/{event_id}")
def update_event(event_id: int, data: EventUpdate, admin: User = Depends(get_admin), db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    updates = data.model_dump(exclude_unset=True)
    if "starts_at" in updates and as_utc_naive(updates["starts_at"]) <= datetime.utcnow():
        raise HTTPException(400, "Event must be in the future")
    if "starts_at" in updates: updates["starts_at"] = as_utc_naive(updates["starts_at"])
    for key, value in updates.items(): setattr(event, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")
    db.refresh(event)
    return event

@app.delete("/api/events/{event_id}")
def delete_event(event_id: int, admin: User = Depends(get_admin), db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    if db.query(Booking).filter(Booking.event_id == event_id).count():
        raise HTTPException(409, "Event has booking history; deletion is blocked")
    db.delete(event); db.commit()
    return {"message": "Event deleted"}

@app.post("/api/events/{event_id}/add-seats")
def add_seats(event_id: int, data: TicketRequest, admin: User = Depends(get_admin), db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    event.seats_available += data.ticket_count
    db.commit()
    return {"event_id": event.id, "seats_available": event.seats_available}

@app.post("/api/events/{event_id}/book", status_code=201)
def book_event(event_id: int, data: TicketRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Atomic conditional update prevents two requests from overselling the same final seats.
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event: raise HTTPException(404, "Event not found")
    if event.starts_at <= datetime.utcnow(): raise HTTPException(400, "Event has already started")
    changed = db.query(Event).filter(Event.id == event_id, Event.seats_available >= data.ticket_count).update(
        {Event.seats_available: Event.seats_available - data.ticket_count}, synchronize_session=False)
    if changed != 1:
        db.rollback()
        raise HTTPException(409, "Not enough seats available")
    booking = Booking(user_id=user.id, event_id=event.id, ticket_count=data.ticket_count,
                      total_price=event.ticket_price * data.ticket_count, status="confirmed")
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return {"id": booking.id, "event_id": event.id, "ticket_count": booking.ticket_count,
            "total_price": booking.total_price, "status": booking.status}

@app.get("/api/bookings/me")
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Booking).filter(Booking.user_id == user.id).order_by(Booking.booked_at.desc()).all()
    return [{"id": b.id, "event_id": b.event_id, "event_name": b.event.name,
             "event_starts_at": b.event.starts_at, "ticket_count": b.ticket_count,
             "total_price": b.total_price, "status": b.status, "booked_at": b.booked_at} for b in rows]

@app.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id, Booking.user_id == user.id).first()
    if not booking: raise HTTPException(404, "Booking not found")
    if booking.status == "cancelled": raise HTTPException(409, "Booking is already cancelled")
    if booking.event.starts_at <= datetime.utcnow(): raise HTTPException(400, "Cancellation is closed after event start")
    booking.status = "cancelled"
    db.query(Event).filter(Event.id == booking.event_id).update(
        {Event.seats_available: Event.seats_available + booking.ticket_count}, synchronize_session=False)
    db.commit()
    return {"message": "Booking cancelled; seats restored"}

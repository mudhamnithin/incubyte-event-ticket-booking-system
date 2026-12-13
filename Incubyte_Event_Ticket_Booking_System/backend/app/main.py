
import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv

# Load backend/.env before importing database configuration.
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=True)

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from .database import Base, engine, get_db, SessionLocal
from .models import User, Event, Booking
from .schemas import (
    RegisterIn,
    LoginIn,
    TokenOut,
    UserOut,
    EventIn,
    EventOut,
    TicketsIn,
    SeatsIn,
    BookingOut,
)
from .security import (
    hash_password,
    verify_password,
    create_token,
    current_user,
    admin_user,
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="EventSphere - Event Ticket Booking API",
    version="1.0.0",
    description="Full-stack event ticket booking system API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# ADMIN INITIALIZATION
# --------------------------------------------------

def seed_admin():
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")

    if not email or not password:
        raise RuntimeError(
            "ADMIN_EMAIL and ADMIN_PASSWORD must be configured in backend/.env"
        )

    email = email.strip().lower()

    db = SessionLocal()

    try:
        admin = (
            db.query(User)
            .filter(User.role == "admin")
            .first()
        )

        if admin:
            # Keep the configured system admin credentials synchronized.
            admin.email = email
            admin.password_hash = hash_password(password)
            admin.name = "System Admin"
        else:
            admin = User(
                name="System Admin",
                email=email,
                password_hash=hash_password(password),
                role="admin",
            )
            db.add(admin)

        db.commit()

        print("Admin account initialized:", email)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


seed_admin()


# --------------------------------------------------
# SAMPLE EVENT INITIALIZATION
# --------------------------------------------------

def seed_sample_events():
    """
    Insert sample events when they do not already exist.
    Existing events and bookings are preserved.
    """

    sample_events = [
        {
            "event_code": "EVT001",
            "name": "Hyderabad Tech Conference",
            "venue": "HITEX Exhibition Centre, Hyderabad",
            "category": "Technology",
            "event_date": datetime(2027, 1, 20, 10, 0),
            "ticket_price": 499,
            "seats_available": 100,
        },
        {
            "event_code": "EVT002",
            "name": "Live Music Festival",
            "venue": "Gachibowli Stadium, Hyderabad",
            "category": "Music",
            "event_date": datetime(2027, 2, 15, 18, 0),
            "ticket_price": 799,
            "seats_available": 200,
        },
        {
            "event_code": "EVT003",
            "name": "Startup Innovation Summit",
            "venue": "T-Hub, Hyderabad",
            "category": "Business",
            "event_date": datetime(2027, 3, 10, 9, 0),
            "ticket_price": 299,
            "seats_available": 150,
        },
    ]

    db = SessionLocal()

    try:
        added_count = 0

        for event_data in sample_events:
            existing_event = (
                db.query(Event)
                .filter(
                    Event.event_code == event_data["event_code"]
                )
                .first()
            )

            if existing_event:
                print(
                    f"Sample event already exists: "
                    f"{event_data['event_code']}"
                )
                continue

            event = Event(**event_data)
            db.add(event)
            added_count += 1

        db.commit()

        print(f"Sample events added: {added_count}")

    except IntegrityError:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


seed_sample_events()


# --------------------------------------------------
# ROOT AND HEALTH
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to EventSphere API",
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

@app.post(
    "/api/auth/register",
    response_model=TokenOut,
    status_code=201,
)
def register(
    data: RegisterIn,
    db: Session = Depends(get_db),
):
    email = data.email.lower()

    existing_user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered",
        )

    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role="user",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "access_token": create_token(user),
        "user": user,
    }


@app.post(
    "/api/auth/login",
    response_model=TokenOut,
)
def login(
    data: LoginIn,
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.email == data.email.lower())
        .first()
    )

    if not user or not verify_password(
        data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
        )

    return {
        "access_token": create_token(user),
        "user": user,
    }


@app.get(
    "/api/auth/me",
    response_model=UserOut,
)
def me(
    user: User = Depends(current_user),
):
    return user


# --------------------------------------------------
# EVENT MANAGEMENT
# --------------------------------------------------

@app.post(
    "/api/events",
    response_model=EventOut,
    status_code=201,
)
def create_event(
    data: EventIn,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_user),
):
    if data.event_date <= datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Past events cannot be created",
        )

    existing_event = (
        db.query(Event)
        .filter(Event.event_code == data.event_code)
        .first()
    )

    if existing_event:
        raise HTTPException(
            status_code=409,
            detail="Event code already exists",
        )

    event = Event(**data.model_dump())

    db.add(event)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Event code already exists",
        )

    db.refresh(event)

    return event


@app.get(
    "/api/events",
    response_model=list[EventOut],
)
def list_events(
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    return (
        db.query(Event)
        .filter(Event.event_date > datetime.now())
        .order_by(Event.event_date)
        .all()
    )


@app.get(
    "/api/events/search",
    response_model=list[EventOut],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    query = db.query(Event).filter(
        Event.event_date > datetime.now()
    )

    if name:
        query = query.filter(
            Event.name.ilike(f"%{name}%")
        )

    if venue:
        query = query.filter(
            Event.venue.ilike(f"%{venue}%")
        )

    if category:
        query = query.filter(
            Event.category.ilike(f"%{category}%")
        )

    if date_from:
        query = query.filter(
            Event.event_date >= date_from
        )

    if date_to:
        query = query.filter(
            Event.event_date <= date_to
        )

    if min_price is not None:
        query = query.filter(
            Event.ticket_price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Event.ticket_price <= max_price
        )

    return query.order_by(Event.event_date).all()


@app.put(
    "/api/events/{event_id}",
    response_model=EventOut,
)
def update_event(
    event_id: int,
    data: EventIn,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_user),
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    if data.event_date <= datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Past events cannot be updated",
        )

    duplicate = (
        db.query(Event)
        .filter(
            Event.event_code == data.event_code,
            Event.id != event_id,
        )
        .first()
    )

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Event code already exists",
        )

    for key, value in data.model_dump().items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


@app.delete(
    "/api/events/{event_id}",
    status_code=204,
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_user),
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    existing_booking = (
        db.query(Booking)
        .filter(Booking.event_id == event_id)
        .first()
    )

    if existing_booking:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete an event with booking history",
        )

    db.delete(event)
    db.commit()


@app.post(
    "/api/events/{event_id}/add-seats",
    response_model=EventOut,
)
def add_seats(
    event_id: int,
    data: SeatsIn,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_user),
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    event.seats_available += data.seats

    db.commit()
    db.refresh(event)

    return event


# --------------------------------------------------
# TICKET BOOKING
# --------------------------------------------------

@app.post(
    "/api/events/{event_id}/book",
    response_model=BookingOut,
    status_code=201,
)
def book_event(
    event_id: int,
    data: TicketsIn,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .with_for_update()
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    if event.event_date <= datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Past events cannot be booked",
        )

    if data.tickets > event.seats_available:
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available",
        )

    event.seats_available -= data.tickets

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        event_name=event.name,
        event_code=event.event_code,
        venue=event.venue,
        tickets=data.tickets,
        unit_price=event.ticket_price,
        total_price=round(
            event.ticket_price * data.tickets,
            2,
        ),
        status="confirmed",
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking


# --------------------------------------------------
# USER BOOKINGS
# --------------------------------------------------

@app.get(
    "/api/bookings/me",
    response_model=list[BookingOut],
)
def my_bookings(
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    return (
        db.query(Booking)
        .filter(Booking.user_id == user.id)
        .order_by(Booking.booked_at.desc())
        .all()
    )


@app.post(
    "/api/bookings/{booking_id}/cancel",
    response_model=BookingOut,
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    booking = (
        db.query(Booking)
        .filter(Booking.id == booking_id)
        .with_for_update()
        .first()
    )

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found",
        )

    if booking.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot cancel another user's booking",
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=409,
            detail="Booking is already cancelled",
        )

    event = (
        db.query(Event)
        .filter(Event.id == booking.event_id)
        .with_for_update()
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Associated event not found",
        )

    if event.event_date <= datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Cancellation is allowed only before the event starts",
        )

    booking.status = "cancelled"
    event.seats_available += booking.tickets

    db.commit()
    db.refresh(booking)

    return booking

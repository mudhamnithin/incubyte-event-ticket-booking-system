EventSphere — Event Ticket Booking System

A full-stack Event Ticket Booking System developed as part of the Incubyte Software Craftsperson Apprenticeship assessment.

EventSphere allows users to discover events, search and filter events, book tickets, view booking history, and cancel bookings. Administrators can manage events, update event details, delete events, and add ticket seats.

Project Repository

GitHub: https://github.com/mudhamnithin/incubyte-event-ticket-booking-system

Technology Stack

Component| Technology
Frontend| React.js, Vite
Backend| Python, FastAPI
ORM| SQLAlchemy
Database| SQLite
Authentication| JWT Bearer Authentication
Password Security| Password Hashing
Testing| Pytest
Version Control| Git and GitHub

Project Structure

Incubyte_Event_Ticket_Booking_System/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── tests/
│   │   └── test_smoke.py
│   │
│   ├── requirements.txt
│   └── schema.sql
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── style.css
│   │
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── prompts/
│   └── README.md
│
├── .gitignore
└── README.md

Features

User Features

- User registration and login.
- Secure password hashing.
- JWT-based authentication.
- Browse upcoming events.
- Search events by name and venue.
- Filter events by category, date, and price.
- Book one or multiple tickets.
- Validate ticket availability.
- View personal booking history.
- Cancel bookings before the event starts.
- Automatically restore seats after successful cancellation.

Admin Features

- Admin authentication and role-based access.
- Create new events.
- View available events.
- Update event details.
- Delete events.
- Add additional seats to existing events.
- Manage event information and ticket availability.

Backend Features

- RESTful API architecture.
- SQLAlchemy database integration.
- SQLite persistent database.
- JWT bearer-token authentication.
- Role-based authorization.
- Booking ownership validation.
- Booking status management.
- Input validation and error handling.

Demo Login Credentials

The following demonstration accounts are intended for project evaluation. Verify that both accounts exist and can log in before submission.

Admin Account

- Email: "admin@eventsphere.com"
- Password: "EventSphere@2026Admin"
- Role: Administrator

User Account

- Email: "testuser@gmail.com"
- Password: "TestUser123!"
- Role: Regular User

Important: These are demonstration credentials previously used during development. Ensure the deployed database contains these accounts. Do not use these passwords for personal accounts or production systems. Rotate them if they are no longer suitable for public demonstration.

Run Locally — Windows PowerShell

Prerequisites

- Python 3.10 or later.
- Node.js and npm.
- Git.
- Visual Studio Code (recommended).

1. Clone the Repository

git clone https://github.com/mudhamnithin/incubyte-event-ticket-booking-system.git

cd incubyte-event-ticket-booking-system

2. Backend Setup

cd backend

py -m venv .venv

.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Configure the required environment variables according to the backend configuration:

$env:ADMIN_EMAIL="admin@eventsphere.com"
$env:ADMIN_PASSWORD="EventSphere@2026Admin"
$env:EVENTSPHERE_SECRET="replace-with-a-long-random-secret"

Start the backend:

uvicorn app.main:app --reload

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

The application initializes the configured administrator account during startup if supported by the backend initialization code.

3. Frontend Setup

Open a new PowerShell terminal:

cd frontend

npm install

npm run dev

Frontend URL:

http://localhost:5173

Database

EventSphere currently uses SQLite for local development.

- Database: SQLite
- Persistence: Local database file
- ORM: SQLAlchemy
- Database initialization: Backend startup

The database file is created automatically when the backend initializes, according to its configured database path.

For production deployment, PostgreSQL is recommended with an appropriate persistent "DATABASE_URL".

API Functionality

Method| Endpoint| Description
POST| "/api/auth/register"| Register a user
POST| "/api/auth/login"| Authenticate user
POST| "/api/events"| Create an event (Admin)
GET| "/api/events"| List events
GET| "/api/events/search"| Search and filter events
PUT| "/api/events/{id}"| Update an event (Admin)
DELETE| "/api/events/{id}"| Delete an event (Admin)
POST| "/api/events/{id}/book"| Book tickets
POST| "/api/events/{id}/add-seats"| Add seats (Admin)
GET| "/api/bookings/me"| View personal bookings
POST| "/api/bookings/{id}/cancel"| Cancel a booking

For request and response details, visit the FastAPI Swagger documentation at "/docs".

Testing

Run backend tests from the "backend" directory with the virtual environment activated:

pytest -q

Testing should cover:

- User registration and login.
- Authentication and authorization.
- Event creation and management.
- Event search and filters.
- Ticket booking and availability.
- Booking history.
- Booking cancellation.
- Seat restoration.
- Invalid requests and edge cases.

Test status: Update this section with the actual test results before submission. Do not report tests as passing unless they have been executed successfully.

Assessment Considerations

Before final submission:

1. Verify all assessment requirements against the original assessment document.
2. Execute the backend test suite.
3. Verify frontend and backend integration.
4. Test both Admin and User accounts.
5. Test booking and cancellation scenarios.
6. Review database transaction and concurrency behavior.
7. Add genuine application screenshots.
8. Include actual AI conversation history in the "prompts/" directory.
9. Review Git commit history.
10. Verify that ".env", passwords, database files, and other sensitive information are not accidentally committed.

AI Usage Disclosure

AI tools were used as development assistance during the EventSphere project.

AI Tool Used: ChatGPT by OpenAI.

Areas where AI assistance was used include:

- Understanding the assessment requirements.
- Discussing project architecture and implementation approaches.
- Assistance with FastAPI backend development.
- Assistance with React frontend development.
- Debugging and resolving implementation issues.
- Understanding JWT authentication and role-based access.
- Reviewing API functionality and database operations.
- Improving project documentation and README structure.
- Preparing testing guidance and Git commands.

Human Contribution

The project author is responsible for the project direction, reviewing generated suggestions, integrating changes, running the application, validating functionality, and making implementation decisions.

AI-generated suggestions were treated as assistance rather than automatically verified results. Actual testing and implementation status should be reported accurately.

AI Conversation History

The "prompts/" directory is intended to contain the genuine AI interaction history relevant to this project.

No fabricated or reconstructed conversation history should be presented as an original export. Secrets, passwords, tokens, and personal information must be redacted before committing conversation exports.

Credits and Acknowledgements

- Project Developer: Mudham Nithin
- Assessment: Incubyte Software Craftsperson Apprenticeship
- AI Development Assistance: ChatGPT by OpenAI
- Frontend Framework: React.js
- Backend Framework: FastAPI
- Database and ORM: SQLite and SQLAlchemy
- Testing Framework: Pytest
- Version Control: Git and GitHub

Thanks to the maintainers and contributors of the open-source technologies used in this project.

Author

Mudham Nithin

B.Tech — Information Technology

GitHub: https://github.com/mudhamnithin

---

EventSphere — Discover Events. Book Tickets. Make Memories.

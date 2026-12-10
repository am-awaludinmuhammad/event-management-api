## Event Management API

## 1. Project Overview

A RESTful API for managing technical events and conferences, built with Django and Django REST Framework.

The application provides functionality for event management, track and session scheduling, speaker management, and attendee registration.

### Key Features

- **Event Management**: Create, retrieve, update, and manage events with different publication statuses.
- **Track Management**: Organize conference sessions into multiple tracks.
- **Session Management**: Schedule sessions, assign speakers, and prevent scheduling conflicts.
- **Speaker Management**: Manage speaker profiles and associate them with conference sessions.
- **Attendee Registration**: Allow attendees to register for published events while enforcing event capacity and preventing duplicate registrations.
- **JWT Authentication**: Secure administrative endpoints using JSON Web Token authentication.
- **API Documentation**: Interactive API documentation powered by drf-spectacular (Swagger UI and ReDoc).

### Technology Stack

- Python
- Django 6.1
- Django REST Framework
- PostgreSQL
- Simple JWT
- drf-spectacular
- Pytest
- Docker & Docker Compose


## 2. Setup Instructions

### Prerequisites

- Docker and Docker Compose (recommended).
- Python 3.13+ (for local development).
- PostgreSQL 16 (for local development without Docker).

### Option 1: Docker Setup (Recommended)

**1. Clone the repository**

```bash
git clone <repository-url>
cd event-management
```

**2. Configure environment variables**

Copy the example environment file:

```bash
cp .env.example .env
```

Update the values in `.env`:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=event_management
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

JWT_SECRET_KEY=your-secret-key
```

Use your own secret keys and database password.

**3. Build and start the containers**

```bash
docker compose up --build -d
```

This starts the Django API and PostgreSQL database. Docker Compose automatically waits for the database health check before starting the API.

**4. Run database migrations**

```bash
docker compose exec api python manage.py migrate
```

**5. Create a superuser**

```bash
docker compose exec api python manage.py createsuperuser
```

**6. Access the API**

- API Base URL: `http://localhost:8000`
- API documentation: See the API Documentation section below.

**Useful Docker commands**

```bash
# View running containers
docker compose ps

# View application logs
docker compose logs -f api

# Stop containers
docker compose down

# Stop containers and remove database volume
docker compose down -v
```

> **Note:** Removing the database volume with `docker compose down -v` will permanently delete the persisted PostgreSQL data.

### Option 2: Local Development (Without Docker)

**1. Clone the repository**

```bash
git clone <repository-url>
cd event-management
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
```

On macOS/Linux:

```bash
source venv/bin/activate
```

On Windows:

```bash
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Copy `.env.example` to `.env` and configure your local PostgreSQL connection.

For example, if PostgreSQL runs locally on its default port:

```env
DB_HOST=localhost
DB_PORT=5432
```

Make sure the database specified by `DB_NAME` exists and the credentials match your local PostgreSQL configuration.

**5. Run database migrations**

```bash
python manage.py migrate
```

**6. Create a superuser**

```bash
python manage.py createsuperuser
```

**7. Start the development server**

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`.


## 3. API Documentation

The API documentation is generated using **drf-spectacular** and provides interactive API references through Swagger UI and ReDoc.

Once the application is running, access the documentation at:

- **Swagger UI:** `http://localhost:8000/api/docs/`
- **ReDoc:** `http://localhost:8000/api/redoc/`

Both interfaces provide an overview of the available API endpoints, request parameters, authentication requirements, and response schemas.


## 4. Testing Instructions

The project uses **pytest** and **pytest-django** for automated testing.

### Run Tests with Docker

Make sure the Docker containers are running, then execute:

```bash
docker compose exec api pytest
```

To run tests for a specific application:

```bash
docker compose exec api pytest apps/events/tests/ -v
```

### Run Tests Locally

Activate your virtual environment and make sure your local PostgreSQL database is running.

Run the entire test suite:

```bash
pytest
```

Run tests for a specific application:

```bash
pytest apps/events/tests/ -v
```

### Test Coverage (Optional)

To generate a test coverage report:

```bash
pytest --cov=apps --cov-report=term-missing
```

The report displays the test coverage percentage and identifies source code lines that are not covered by tests.


## 5. Assumptions and Design Decisions

The following assumptions and design decisions were made to define the project scope and API behavior.


### Authentication and Authorization

- JWT authentication is used for authenticated API requests.
- Administrative endpoints are restricted to users with staff privileges.
- Public endpoints are accessible without administrative privileges.
- Attendee account authentication is outside the current project scope.

### Event Management

- Only published events are visible through public event endpoints.
- Draft and cancelled events are accessible only through administrative endpoints.
- Event slugs are used for public event retrieval, while database IDs are used for administrative operations.

### Track and Session Management

- Tracks and sessions are managed through administrative endpoints.
- Each track belongs to an event, and each session belongs to a track.
- Tracks and sessions are managed as separate resources rather than using deeply nested endpoints.

### Scheduling Rules

- Sessions within the same track cannot have overlapping time slots.
- A speaker cannot be assigned to multiple sessions that overlap, even across different tracks.
- Sessions in different tracks may run simultaneously when they have different speakers.
- Adjacent sessions are allowed.

### Attendee Registration Without Account Creation

**Decision:**
- Attendees can register for an event without creating an account or logging in.
- The system stores attendee information and associates it with a user record that does not have a usable password.
- Attendee registration is separate from account authentication.

**Reasoning:**

Requiring users to create an account just to attend an event introduces unnecessary friction. A simpler registration process provides a better user experience and reduces barriers for potential attendees.

**Trade-offs:**
- Attendees cannot log in to manage or view their registrations in the current scope.
- Email ownership is not verified during registration.

**Future Improvement:**

Implement passwordless authentication using email OTP. Attendees could verify their email address and access their registration history without needing a traditional password.

### Attendee Registration Rules

- An attendee can register for an event only once.
- Event capacity must not be exceeded during registration.
- Registration records are associated with a user record and an event.

### API Design

- API endpoints are versioned using the `/api/v1/` prefix.
- Django REST Framework generic views are used to keep resource operations explicit and consistent.
- API documentation is generated using drf-spectacular.
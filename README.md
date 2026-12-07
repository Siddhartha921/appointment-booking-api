# Appointment Booking REST API

A RESTful backend application built using Django REST Framework that allows customers to book appointments with service providers.

## Features

- User registration and JWT authentication
- Customer and provider roles
- Service management with provider ownership
- Appointment booking and management
- Automatic appointment end-time calculation
- Prevention of past and overlapping bookings
- Appointment confirmation, rejection, cancellation and completion
- Appointment dashboard summary
- Filtering, searching, ordering and pagination
- Automated API tests
- Swagger and ReDoc API documentation

## Tech Stack

- Python
- Django
- Django REST Framework
- SQLite
- Simple JWT
- django-filter
- drf-spectacular

## Project Structure

```text
appointment-booking-api/
├── config/
├── bookings/
│   ├── migrations/
│   ├── tests/
│   │   └── test_api.py
│   ├── models.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── views.py
│   ├── admin.py
│   └── urls.py
├── manage.py
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd appointment-booking-api
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply migrations:

```bash
python manage.py migrate
```

5. Create an administrator:

```bash
python manage.py createsuperuser
```

6. Start the development server:

```bash
python manage.py runserver
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/register/` | Register customer |
| POST | `/api/token/` | Obtain JWT tokens |
| POST | `/api/token/refresh/` | Refresh access token |
| GET | `/api/services/` | List services |
| POST | `/api/services/` | Create service |
| GET | `/api/appointments/` | List appointments |
| POST | `/api/appointments/` | Book appointment |
| GET | `/api/appointments/summary/` | Dashboard statistics |
| POST | `/api/appointments/{id}/confirm/` | Confirm appointment |
| POST | `/api/appointments/{id}/reject/` | Reject appointment |
| POST | `/api/appointments/{id}/cancel/` | Cancel appointment |
| POST | `/api/appointments/{id}/complete/` | Complete appointment |

## API Documentation

Once the development server is running:

- Swagger: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI Schema: `/api/schema/`

## Automated Testing

Run the test suite:

```bash
python manage.py test bookings
```

## User Roles

**Customer**
- Browse available services
- Book appointments
- View personal appointments
- Cancel eligible appointments

**Provider**
- Create and manage services
- View appointments for their services
- Confirm or reject bookings
- Mark confirmed appointments as completed

## Future Improvements

- PostgreSQL database integration
- Stronger concurrent booking protection
- Email notifications
- Online payment integration
- Frontend dashboard
- Production deployment

## Author

Siddhartha Yaganti

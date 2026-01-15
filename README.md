# Employee Management API

A secure REST API built with FastAPI to manage employees with CRUD operations and JWT authentication.

## Features
- Employee CRUD operations
- JWT Authentication (OAuth2 password flow)
- Pagination and filtering
- Validation and error handling
- OpenAPI documentation (Swagger)
- Basic unit tests

## Tech Stack
- FastAPI
- SQLAlchemy
- SQLite
- JWT (python-jose)
- Passlib

## Setup Instructions

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload

## Authentication

Endpoint:

POST /api/employees/token


Credentials:

username: admin
password: admin123

Protected Endpoints

All /api/employees/* endpoints require:

Authorization: Bearer <token>

Pagination & Filtering
GET /api/employees/?page=1
GET /api/employees/?department=IT
GET /api/employees/?role=Developer

Testing
pytest
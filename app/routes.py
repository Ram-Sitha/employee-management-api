from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta

from fastapi.security import OAuth2PasswordRequestForm

from app.database import SessionLocal
from app import crud, schemas
from app.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    Token,
)

router = APIRouter(prefix="/api/employees", tags=["Employees"])


# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



# AUTHENTICATION – TOKEN API

@router.post(
    "/token",
    response_model=Token,
    tags=["Authentication"],
    responses={
        401: {
            "description": "Invalid credentials",
            "content": {
                "application/json": {
                    "example": {"detail": "Incorrect username or password"}
                }
            },
        }
    },
)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return {"access_token": access_token, "token_type": "bearer"}



#EMPLOYEE APIs (JWT PROTECTED)

# CREATE EMPLOYEE
@router.post(
    "/",
    response_model=schemas.EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {
            "description": "Bad Request",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Employee with this email already exists"
                    }
                }
            },
        }
    },
)
def create_employee(
    employee: schemas.EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    return crud.create_employee(db, employee)


#LIST EMPLOYEES (Pagination + Filtering)
@router.get(
    "/",
    response_model=List[schemas.EmployeeResponse],
    responses={200: {"description": "List of employees"}},
)
def list_employees(
    page: int = Query(1, ge=1),
    department: str | None = None,
    role: str | None = None,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    skip = (page - 1) * 10
    return crud.get_employees(
        db,
        skip=skip,
        limit=10,
        department=department,
        role=role,
    )


#GET EMPLOYEE BY ID
@router.get(
    "/{employee_id}",
    response_model=schemas.EmployeeResponse,
    responses={
        404: {
            "description": "Employee not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Employee not found"}
                }
            },
        }
    },
)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    employee = crud.get_employee(db, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


#UPDATE EMPLOYEE
@router.put(
    "/{employee_id}",
    response_model=schemas.EmployeeResponse,
    responses={
        400: {
            "description": "Duplicate email",
            "content": {
                "application/json": {
                    "example": {"detail": "Email already exists"}
                }
            },
        },
        404: {
            "description": "Employee not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Employee not found"}
                }
            },
        },
    },
)
def update_employee(
    employee_id: int,
    employee: schemas.EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    updated = crud.update_employee(db, employee_id, employee)
    if not updated:
        raise HTTPException(status_code=404, detail="Employee not found")
    return updated


#DELETE EMPLOYEE
@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {
            "description": "Employee not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Employee not found"}
                }
            },
        }
    },
)
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    deleted = crud.delete_employee(db, employee_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")

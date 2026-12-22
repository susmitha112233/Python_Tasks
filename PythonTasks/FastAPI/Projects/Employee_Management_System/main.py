# ============================================================
# EMPLOYEE MANAGEMENT SYSTEM  (FastAPI + SQLAlchemy + SQLite)
# Run:  uvicorn main:app --reload
# Docs: http://127.0.0.1:8000/docs
# ============================================================

from datetime import date, datetime
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    Date, Float, ForeignKey, String, UniqueConstraint, create_engine, func,
)
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker,
)

# ------------------------------------------------------------
# 1. DATABASE SETUP
# ------------------------------------------------------------
# To use MySQL instead, change to:
# "mysql+mysqlconnector://root:PASSWORD@localhost/employee_management"
DATABASE_URL = "sqlite:///./employees.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------
# 2. DATABASE MODELS
# ------------------------------------------------------------
class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    department: Mapped[str] = mapped_column(String(80), index=True)
    designation: Mapped[str] = mapped_column(String(80))
    salary: Mapped[float] = mapped_column(Float)
    hire_date: Mapped[date] = mapped_column(Date, default=date.today)

    attendance: Mapped[List["Attendance"]] = relationship(
        back_populates="employee", cascade="all, delete-orphan"
    )


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("employee_id", "attendance_date"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    attendance_date: Mapped[date] = mapped_column(Date, default=date.today)
    status: Mapped[str] = mapped_column(String(20), default="Present")
    marked_at: Mapped[datetime] = mapped_column(default=datetime.now)

    employee: Mapped[Employee] = relationship(back_populates="attendance")


Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 3. SCHEMAS (request / response validation)
# ------------------------------------------------------------
ATTENDANCE_STATUSES = "^(Present|Absent|Leave|Half Day)$"


class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: Optional[str] = Field(default=None, max_length=20)
    department: str = Field(min_length=2, max_length=80)
    designation: str = Field(min_length=2, max_length=80)
    salary: float = Field(gt=0)
    hire_date: Optional[date] = None


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: Optional[str] = Field(default=None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: Optional[str] = Field(default=None, max_length=20)
    department: Optional[str] = Field(default=None, min_length=2, max_length=80)
    designation: Optional[str] = Field(default=None, min_length=2, max_length=80)
    salary: Optional[float] = Field(default=None, gt=0)
    hire_date: Optional[date] = None


class EmployeeOut(EmployeeCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hire_date: date


class AttendanceCreate(BaseModel):
    attendance_date: date = Field(default_factory=date.today)
    status: str = Field(default="Present", pattern=ATTENDANCE_STATUSES)


class AttendanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: int
    attendance_date: date
    status: str
    marked_at: datetime


# ------------------------------------------------------------
# 4. APP + HELPERS
# ------------------------------------------------------------
app = FastAPI(title="Employee Management System", version="1.0.0")


def get_employee_or_404(db: Session, employee_id: int) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Employee not found")
    return employee


def ensure_email_free(db: Session, email: str, exclude_id: Optional[int] = None):
    query = db.query(Employee).filter(func.lower(Employee.email) == email.lower())
    if exclude_id is not None:
        query = query.filter(Employee.id != exclude_id)
    if query.first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists")


@app.get("/", tags=["Root"])
def root():
    return {"message": "Employee Management System API is running. See /docs"}


# ------------------------------------------------------------
# 5. EMPLOYEE CRUD
# ------------------------------------------------------------
@app.post("/employees", response_model=EmployeeOut,
          status_code=status.HTTP_201_CREATED, tags=["Employees"])
def add_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    ensure_email_free(db, payload.email)
    data = payload.model_dump()
    if data["hire_date"] is None:
        data["hire_date"] = date.today()
    employee = Employee(**data)
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


@app.get("/employees", response_model=List[EmployeeOut], tags=["Employees"])
def get_all_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.query(Employee).order_by(Employee.id).offset(skip).limit(limit).all()


# NOTE: this route has a different path depth from /employees/{id},
# so there is no clash between the two.
@app.get("/employees/department/{name}", response_model=List[EmployeeOut],
         tags=["Employees"])
def get_employees_by_department(name: str, db: Session = Depends(get_db)):
    employees = (
        db.query(Employee)
        .filter(func.lower(Employee.department) == name.lower())
        .order_by(Employee.id)
        .all()
    )
    if not employees:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"No employees found in department '{name}'")
    return employees


@app.get("/employees/{id}", response_model=EmployeeOut, tags=["Employees"])
def get_employee_by_id(id: int, db: Session = Depends(get_db)):
    return get_employee_or_404(db, id)


@app.put("/employees/{id}", response_model=EmployeeOut, tags=["Employees"])
def update_employee(id: int, payload: EmployeeUpdate, db: Session = Depends(get_db)):
    employee = get_employee_or_404(db, id)
    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No fields provided to update")
    if "email" in changes and changes["email"] is not None:
        ensure_email_free(db, changes["email"], exclude_id=id)

    for field, value in changes.items():
        if value is not None:
            setattr(employee, field, value)

    db.commit()
    db.refresh(employee)
    return employee


@app.delete("/employees/{id}", tags=["Employees"])
def delete_employee(id: int, db: Session = Depends(get_db)):
    employee = get_employee_or_404(db, id)
    db.delete(employee)  # attendance rows are removed through the cascade
    db.commit()
    return {"message": f"Employee {id} deleted successfully"}


# ------------------------------------------------------------
# 6. ATTENDANCE
# ------------------------------------------------------------
@app.post("/attendance/{id}", response_model=AttendanceOut,
          status_code=status.HTTP_201_CREATED, tags=["Attendance"])
def mark_attendance(
    id: int,
    payload: AttendanceCreate = AttendanceCreate(),
    db: Session = Depends(get_db),
):
    """Mark attendance for an employee. Body is optional: defaults to Present, today."""
    get_employee_or_404(db, id)

    already = (
        db.query(Attendance)
        .filter(Attendance.employee_id == id,
                Attendance.attendance_date == payload.attendance_date)
        .first()
    )
    if already:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Attendance already marked for {payload.attendance_date}",
        )

    record = Attendance(
        employee_id=id,
        attendance_date=payload.attendance_date,
        status=payload.status,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/attendance", response_model=List[AttendanceOut], tags=["Attendance"])
def get_attendance_records(
    employee_id: Optional[int] = None,
    attendance_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Attendance)
    if employee_id is not None:
        query = query.filter(Attendance.employee_id == employee_id)
    if attendance_date is not None:
        query = query.filter(Attendance.attendance_date == attendance_date)
    return query.order_by(Attendance.attendance_date.desc(), Attendance.id).all()


# ------------------------------------------------------------
# 7. SALARY + SEARCH
# ------------------------------------------------------------
@app.get("/high-salary-employees", response_model=List[EmployeeOut],
         tags=["Reports"])
def get_high_salary_employees(
    min_salary: float = Query(50000, ge=0, description="Salary threshold"),
    db: Session = Depends(get_db),
):
    return (
        db.query(Employee)
        .filter(Employee.salary >= min_salary)
        .order_by(Employee.salary.desc())
        .all()
    )


@app.get("/search-employee/{name}", response_model=List[EmployeeOut],
         tags=["Reports"])
def search_employee_by_name(name: str, db: Session = Depends(get_db)):
    employees = (
        db.query(Employee)
        .filter(Employee.name.ilike(f"%{name}%"))
        .order_by(Employee.name)
        .all()
    )
    if not employees:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            f"No employee found matching '{name}'")
    return employees

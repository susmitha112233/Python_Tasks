"""Student Management System - FastAPI backend (port 8000)."""
import os
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from sqlalchemy import Column, Integer, String, create_engine, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, declarative_base, sessionmaker

# Create the database first:  CREATE DATABASE student_db;
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:root@localhost:3306/student_db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class StudentDB(Base):
    __tablename__ = "student_records"
    id = Column(Integer, primary_key=True)                  # auto-generated
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(120), unique=True, nullable=False)  # unique per student
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    department = Column(String(60), nullable=False)
    class_group = Column(String(40), nullable=False)
    languages = Column(String(255), default="")


class StudentIn(BaseModel):
    """Validates the data sent by the Add and Edit forms."""
    model_config = ConfigDict(str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    age: int = Field(ge=15, le=80)
    gender: Literal["Female", "Male", "Other"]
    department: str = Field(min_length=1, max_length=60)
    class_group: str = Field(min_length=1, max_length=40)
    languages: str = Field(default="", max_length=255)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()


class StudentOut(StudentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


Base.metadata.create_all(engine)


def seed() -> None:
    """Insert 10 sample students when the table is empty."""
    rows = [
        ("Aarav", "Sharma", 20, "Male", "Computer Science", "CSE-A", "Python, Java"),
        ("Diya", "Reddy", 19, "Female", "Information Technology", "IT-B", "Python, SQL"),
        ("Rohan", "Verma", 21, "Male", "Electronics", "ECE-A", "C, C++"),
        ("Sneha", "Iyer", 20, "Female", "Computer Science", "CSE-B", "Java, JavaScript"),
        ("Kiran", "Rao", 22, "Male", "Mechanical", "ME-A", "Python"),
        ("Ananya", "Das", 19, "Female", "Information Technology", "IT-A", "HTML, CSS"),
        ("Imran", "Khan", 21, "Male", "Computer Science", "CSE-A", "Go, Python"),
        ("Priya", "Nair", 20, "Female", "Electronics", "ECE-B", "C, Python"),
        ("Vikram", "Singh", 23, "Male", "Civil", "CE-A", "SQL"),
        ("Meera", "Joshi", 18, "Female", "Computer Science", "CSE-B", "Python, R"),
    ]
    keys = ("first_name", "last_name", "age", "gender", "department", "class_group", "languages")
    with SessionLocal() as db:
        if db.query(StudentDB).count() == 0:
            db.add_all(StudentDB(**dict(zip(keys, r)), email=f"{r[0].lower()}@example.com") for r in rows)
            db.commit()


seed()

app = FastAPI(title="Student Management API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5001", "http://127.0.0.1:5001"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    with SessionLocal() as db:
        yield db


def find_or_404(db: Session, student_id: int) -> StudentDB:
    student = db.get(StudentDB, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    return student


def check_duplicates(db, data: StudentIn, allow_same_name: bool, own_id: int | None = None):
    """Email must be unique. A repeated name needs the user's confirmation."""
    others = db.query(StudentDB)
    if own_id is not None:
        others = others.filter(StudentDB.id != own_id)
    if others.filter(StudentDB.email == data.email).first():
        raise HTTPException(409, {"code": "email", "message": "A student with this email already exists."})
    same_name = others.filter(
        func.lower(StudentDB.first_name) == data.first_name.lower(),
        func.lower(StudentDB.last_name) == data.last_name.lower(),
    ).first()
    if same_name and not allow_same_name:
        raise HTTPException(409, {"code": "name", "message": "A student with this name already exists."})


def save(db: Session, student: StudentDB) -> StudentDB:
    try:
        db.commit()
    except IntegrityError:  # two requests used the same email at once
        db.rollback()
        raise HTTPException(409, {"code": "email", "message": "This email is already used."})
    db.refresh(student)
    return student


@app.get("/students", response_model=list[StudentOut])
def list_students(search: str = Query("", max_length=100), db: Session = Depends(get_db)):
    """List all students, or search by first, last or full name."""
    query = db.query(StudentDB)
    term = search.strip()
    if term:
        full_name = func.concat(StudentDB.first_name, " ", StudentDB.last_name)
        query = query.filter(or_(
            StudentDB.first_name.contains(term, autoescape=True),
            StudentDB.last_name.contains(term, autoescape=True),
            full_name.contains(term, autoescape=True),
        ))
    return query.order_by(StudentDB.id).all()


@app.post("/students", response_model=StudentOut, status_code=201)
def create_student(data: StudentIn, allow_same_name: bool = False, db: Session = Depends(get_db)):
    check_duplicates(db, data, allow_same_name)
    student = StudentDB(**data.model_dump())
    db.add(student)
    return save(db, student)


@app.put("/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, data: StudentIn, allow_same_name: bool = False,
                   db: Session = Depends(get_db)):
    student = find_or_404(db, student_id)
    check_duplicates(db, data, allow_same_name, own_id=student_id)
    for key, value in data.model_dump().items():
        setattr(student, key, value)
    return save(db, student)


@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db.delete(find_or_404(db, student_id))
    db.commit()
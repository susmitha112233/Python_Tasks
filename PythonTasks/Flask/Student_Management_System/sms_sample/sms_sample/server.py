# ============================================================
# Student Management System - FastAPI + MySQL (REST API)
# Run:  uvicorn server:app --reload --port 8000
# ============================================================
import os

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, text, Column, Integer, String
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# Database configuration
# Format: mysql+pymysql://USER:PASSWORD@HOST:PORT/DATABASE
# Change the password here, or set the DATABASE_URL variable.
# ------------------------------------------------------------
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://root:root@localhost:3306/sms_db"
)


def create_database_if_missing():
    """Create the MySQL database so you don't have to do it by hand."""
    url = make_url(DATABASE_URL)
    if not url.drivername.startswith("mysql"):
        return
    server_engine = create_engine(url.set(database=""))
    with server_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{url.database}`"))
    server_engine.dispose()


create_database_if_missing()
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# ------------------------------------------------------------
# Table model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    course = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)


Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# Schema (Pydantic)
# ------------------------------------------------------------
class Student(BaseModel):
    id: int = Field(gt=0, le=2147483647)
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    course: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=3, le=120)

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)


# ------------------------------------------------------------
# App
# ------------------------------------------------------------
app = FastAPI(title="Student Management System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5001", "http://127.0.0.1:5001"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def find_student(student_id: int, db: Session) -> StudentDB:
    student = db.get(StudentDB, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


def save(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="ID or email already exists")


@app.get("/")
def home():
    return {"message": "Student Management System API"}


# CREATE
@app.post("/students", status_code=201)
def create_student(student: Student, db: Session = Depends(get_db)):
    new_student = StudentDB(**student.model_dump())
    db.add(new_student)
    save(db)
    return {"message": "Created", "data": Student.model_validate(new_student)}


# READ ALL
@app.get("/students")
def get_all(db: Session = Depends(get_db)):
    students = db.query(StudentDB).order_by(StudentDB.id).all()
    return {"count": len(students), "data": [Student.model_validate(s) for s in students]}


# READ ONE
@app.get("/students/{student_id}")
def get_one(student_id: int, db: Session = Depends(get_db)):
    return Student.model_validate(find_student(student_id, db))


# UPDATE
@app.put("/students/{student_id}")
def update_student(student_id: int, updated: Student, db: Session = Depends(get_db)):
    student = find_student(student_id, db)
    for field, value in updated.model_dump(exclude={"id"}).items():
        setattr(student, field, value)
    save(db)
    return {"message": "Updated", "data": Student.model_validate(student)}


# DELETE
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db.delete(find_student(student_id, db))
    db.commit()
    return {"message": "Deleted"}
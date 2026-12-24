# ============================================================
# FastAPI Student Management System (CRUD) - MySQL Version
# Run: uvicorn sms_mysql:app --reload   (port 8000)
# ============================================================
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session
 
app = FastAPI(title="Student Management System")
 
# Allow the Flask UI (port 5001) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5001", "http://localhost:5001"],
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# mysql+pymysql://username:password@host:port/database
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/student_db"
 
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
 
 
class StudentDB(Base):
    __tablename__ = "students"
 
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255))
    age = Column(Integer)
    course = Column(String(255))
    marks = Column(Float)
 
 
Base.metadata.create_all(bind=engine)
 
 
class Student(BaseModel):
    """Used to add and update a student."""
    name: str = Field(min_length=1, max_length=255)
    age: int = Field(ge=1, le=120)
    course: str = Field(min_length=1, max_length=255)
    marks: float = Field(ge=0, le=100)
 
 
class StudentOut(Student):
    model_config = ConfigDict(from_attributes=True)
    id: int
 
 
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
 
 
@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management"}
 
 
@app.post("/students")
def add_student(data: Student, db: Session = Depends(get_db)):
    student = StudentDB(**data.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return {"message": "Student added successfully",
            "student": StudentOut.model_validate(student)}
 
 
@app.get("/students")
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).order_by(StudentDB.id).all()
    return {"count": len(students),
            "students": [StudentOut.model_validate(s) for s in students]}
 
 
@app.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return find_student(student_id, db)
 
 
@app.put("/students/{student_id}")
def update_student(student_id: int, data: Student, db: Session = Depends(get_db)):
    student = find_student(student_id, db)
    for key, value in data.model_dump().items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return {"message": "Student updated successfully",
            "student": StudentOut.model_validate(student)}
 
 
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db.delete(find_student(student_id, db))
    db.commit()
    return {"message": "Student deleted successfully"}
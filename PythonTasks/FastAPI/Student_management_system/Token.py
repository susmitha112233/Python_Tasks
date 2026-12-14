# ============================================================
# FASTAPI STUDENT MANAGEMENT SYSTEM + JWT AUTHENTICATION
# ============================================================

# ============================================================
# INSTALL REQUIRED PACKAGES
# ============================================================

# pip install fastapi uvicorn python-jose

# ============================================================
# IMPORTS
# ============================================================

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from typing import List


# ============================================================
# CREATE FASTAPI APPLICATION
# ============================================================

app = FastAPI()


# ============================================================
# JWT CONFIGURATION
# ============================================================

SECRET_KEY = "mysecretkey"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE = timedelta(minutes=10)


# ============================================================
# PYDANTIC MODELS
# ============================================================

class StudentCreate(BaseModel):
    name: str
    age: int
    course: str
    marks: float


class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: float


class Login(BaseModel):
    username: str
    password: str


# ============================================================
# TEMPORARY DATABASE USING LIST
# ============================================================

students: List[Student] = []


# ============================================================
# CREATE JWT TOKEN
# ============================================================

def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + ACCESS_TOKEN_EXPIRE

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


# ============================================================
# TOKEN VALIDATION
# ============================================================

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def verify_token(token: str = Depends(oauth2_scheme)):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except JWTError:

        raise HTTPException(
            status_code=401,
            detail="Token expired or invalid"
        )


# ============================================================
# HOME API
# ============================================================

@app.get("/")
def home():

    return {
        "message": "Student Management System with JWT"
    }


# ============================================================
# LOGIN API
# ============================================================

@app.post("/login")
def login(user: Login):

    if user.username != "admin" or user.password != "admin123":

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token(
        data={"sub": user.username}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": "10 minutes"
    }


# ============================================================
# CREATE STUDENT - POST
# ============================================================

@app.post("/students")
def create_student(
    student: StudentCreate,
    user: str = Depends(verify_token)
):

    new_id = max(
        (s.id for s in students),
        default=0
    ) + 1

    new_student = Student(
        id=new_id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    students.append(new_student)

    return {
        "message": "Student added successfully",
        "data": new_student
    }


# ============================================================
# GET ALL STUDENTS - GET
# ============================================================

@app.get("/students")
def get_all_students(
    user: str = Depends(verify_token)
):

    return {
        "count": len(students),
        "data": students
    }


# ============================================================
# GET STUDENT BY ID - GET
# ============================================================

@app.get("/students/{student_id}")
def get_student(
    student_id: int,
    user: str = Depends(verify_token)
):

    for student in students:

        if student.id == student_id:

            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ============================================================
# UPDATE STUDENT - PUT
# ============================================================

@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    updated: StudentCreate,
    user: str = Depends(verify_token)
):

    for index, student in enumerate(students):

        if student.id == student_id:

            updated_student = Student(
                id=student_id,
                name=updated.name,
                age=updated.age,
                course=updated.course,
                marks=updated.marks
            )

            students[index] = updated_student

            return {
                "message": "Student updated successfully",
                "data": updated_student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ============================================================
# DELETE STUDENT - DELETE
# ============================================================

@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    user: str = Depends(verify_token)
):

    for index, student in enumerate(students):

        if student.id == student_id:

            deleted = students.pop(index)

            return {
                "message": "Student deleted successfully",
                "data": deleted
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ============================================================
# RUN SERVER
# ============================================================

# uvicorn main:app --reload

# ============================================================
# SWAGGER DOCUMENTATION
# ============================================================

# http://127.0.0.1:8000/docs

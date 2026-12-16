# ============================================================
# Student Management System using FastAPI
# CRUD Operations - Python List Version
# ============================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ------------------------------------------------------------
# Create FastAPI Application
# ------------------------------------------------------------

app = FastAPI()

# ------------------------------------------------------------
# Temporary Storage using Python List
# ------------------------------------------------------------

students = []

# ------------------------------------------------------------
# Pydantic Model
# ------------------------------------------------------------

class Student(BaseModel):
    name: str
    age: int
    course: str
    marks: float


# ------------------------------------------------------------
# Home Route
# ------------------------------------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to Student Management System"}


# ------------------------------------------------------------
# 1. CREATE STUDENT
# POST /students
# ------------------------------------------------------------

@app.post("/students")
def add_student(student: Student):

    new_id = max(
        (s["id"] for s in students),
        default=0
    ) + 1

    new_student = {
        "id": new_id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }

    students.append(new_student)

    return {
        "message": "Student added successfully"
    }


# ------------------------------------------------------------
# 2. READ ALL STUDENTS
# GET /students
# ------------------------------------------------------------

@app.get("/students")
def get_all_students():

    return {
        "count": len(students),
        "data": students
    }


# ------------------------------------------------------------
# 3. READ STUDENT BY ID
# GET /students/{id}
# ------------------------------------------------------------

@app.get("/students/{id}")
def get_student(id: int):

    for student in students:
        if student["id"] == id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ------------------------------------------------------------
# 4. UPDATE STUDENT
# PUT /students/{id}
# ------------------------------------------------------------

@app.put("/students/{id}")
def update_student(id: int, updated: Student):

    for student in students:

        if student["id"] == id:

            student["name"] = updated.name
            student["age"] = updated.age
            student["course"] = updated.course
            student["marks"] = updated.marks

            return {
                "message": "Student updated successfully",
                "data": student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ------------------------------------------------------------
# 5. DELETE STUDENT
# DELETE /students/{id}
# ------------------------------------------------------------

@app.delete("/students/{id}")
def delete_student(id: int):

    for student in students:

        if student["id"] == id:

            students.remove(student)

            return {
                "message": "Student deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


# ------------------------------------------------------------
# Run FastAPI Server
# ------------------------------------------------------------

if _name_ == "_main_":
    import uvicorn

    uvicorn.run(
        "FastAPI_Q1:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
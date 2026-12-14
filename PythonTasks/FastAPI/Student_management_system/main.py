# Import FastAPI and required modules
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Create FastAPI application
app = FastAPI()

# Student data model
class Student(BaseModel):
    name: str
    age: int
    course: str
    marks: float

# Temporary student storage
students = []

# Q1: Create FastAPI Application
@app.get("/")
def home():
    return {
        "message": "Welcome to Student Management System"
    }

# Q2: Add Student
@app.post("/students")
def add_student(student: Student):

    new_student = student.dict()
    new_student["id"] = len(students) + 1

    students.append(new_student)

    return {
        "message": "Student added successfully"
    }

# Q3: Get All Students
@app.get("/students")
def get_students():

    return students

# Q4: Get Student By ID
@app.get("/students/{id}")
def get_student(id: int):

    for student in students:
        if student["id"] == id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

# Q5: Update Student
@app.put("/students/{id}")
def update_student(id: int, updated_student: Student):

    for student in students:
        if student["id"] == id:

            student["name"] = updated_student.name
            student["age"] = updated_student.age
            student["course"] = updated_student.course
            student["marks"] = updated_student.marks

            return {
                "message": "Student updated successfully",
                "student": student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

# Q6: Delete Student
@app.delete("/students/{id}")
def delete_student(id: int):

    for student in students:
        if student["id"] == id:
            students.remove(student)
            return {"message": "Student deleted successfully"}

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )
# ============================================================
# 📚 FastAPI Library Management System - MongoDB Atlas + MongoEngine
# Soft delete: books are never removed, they are only marked as deleted
# Penalty: a fine in Rs is charged for every day a book is returned late
# pip install fastapi uvicorn mongoengine pymongo certifi dnspython
# ============================================================

from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import (
    connect, Document, IntField, StringField, BooleanField, DateTimeField
)

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 📏 Library Rules (change these values as needed)
# ------------------------------------------------------------
LOAN_DAYS = -1      # number of days a book can be kept before it is due
FINE_PER_DAY = 5   # penalty in Rs for every day the book is late

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
# ⚠️ Paste YOUR OWN connection string from MongoDB Atlas here.
# Replace <username>, <password> and <cluster> with your values.
MONGO_URL = "mongodb+srv://susmitha87900_db_user:Sony123@cluster0.20tiac3.mongodb.net/lms_db?retryWrites=true&w=majority"
'''
mongodb+srv://username:password@clustername.xxxxx.mongodb.net/library_db?retryWrites=true&w=majority
│              │        │        │                              │
│              │        │        │                              └── Database name
│              │        │        └──────────────────────────────── Cluster URL
│              │        └───────────────────────────────────────── Password
│              └────────────────────────────────────────────────── Username
└───────────────────────────────────────────────────────────────── MongoDB protocol
'''
import certifi
connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
# 🧱 MongoDB Model (Collection: books)
# ------------------------------------------------------------
class BookDB(Document):
    id = IntField(primary_key=True)
    title = StringField(required=True)
    author = StringField(required=True)

    # Issue / return status
    is_issued = BooleanField(default=False)
    issued_date = DateTimeField(null=True)
    due_date = DateTimeField(null=True)

    # Soft delete (the document stays in the collection)
    is_deleted = BooleanField(default=False)
    deleted_date = DateTimeField(null=True)

    meta = {
        "collection": "books"
    }

# ------------------------------------------------------------
# 🧾 Pydantic Schema
# ------------------------------------------------------------
# Data sent by the client (id is NOT sent, it is auto-generated)
class BookIn(BaseModel):
    title: str
    author: str

# ------------------------------------------------------------
# 🔧 Helpers
# ------------------------------------------------------------
def now():
    return datetime.now(timezone.utc)


# MongoDB may return dates with or without timezone, so make them comparable
def to_naive_utc(dt):
    if dt.tzinfo:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


# Penalty = late days x FINE_PER_DAY (only for an issued book past its due date)
def calculate_penalty(book):
    if not book.is_issued or not book.due_date:
        return 0, 0

    due = to_naive_utc(book.due_date).date()
    today = to_naive_utc(now()).date()

    days_overdue = (today - due).days

    if days_overdue <= 0:
        return 0, 0

    return days_overdue, days_overdue * FINE_PER_DAY


# Convert a book document into a JSON-friendly dictionary
def book_to_dict(book):
    days_overdue, penalty = calculate_penalty(book)

    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "is_issued": book.is_issued,
        "issued_date": book.issued_date.isoformat() if book.issued_date else None,
        "due_date": book.due_date.isoformat() if book.due_date else None,
        "days_overdue": days_overdue,
        "penalty": penalty
    }


# Find a book that is NOT soft deleted (returns None if missing or deleted)
def find_book(book_id: int):
    return BookDB.objects(id=book_id, is_deleted=False).first()

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Library Management System + MongoDB Atlas 🚀"}

# ------------------------------------------------------------
# ✅ 1. ADD NEW BOOK   (POST /books)
# ------------------------------------------------------------
@app.post("/books")
def add_book(book: BookIn):

    # Next id = last id + 1 (soft deleted books are counted too,
    # so an id is never reused)
    last = BookDB.objects.order_by("-id").first()
    new_id = last.id + 1 if last else 1

    new_book = BookDB(
        id=new_id,
        title=book.title,
        author=book.author
    )

    new_book.save()

    return {
        "message": "Book added successfully",
        "id": new_id
    }

# ------------------------------------------------------------
# ✅ 2. GET ALL BOOKS   (GET /books)
# ------------------------------------------------------------
@app.get("/books")
def get_all_books():

    books = BookDB.objects(is_deleted=False)

    data = [book_to_dict(book) for book in books]

    return {
        "count": len(data),
        "data": data
    }

# ------------------------------------------------------------
# ✅ 3. GET BOOK BY ID   (GET /books/{id})
# ------------------------------------------------------------
@app.get("/books/{id}")
def get_book(id: int):

    book = find_book(id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book_to_dict(book)

# ------------------------------------------------------------
# ✅ 4. UPDATE BOOK DETAILS   (PUT /books/{id})
# ------------------------------------------------------------
@app.put("/books/{id}")
def update_book(id: int, updated: BookIn):

    book = find_book(id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    book.title = updated.title
    book.author = updated.author

    book.save()

    return {
        "message": "Book updated successfully"
    }

# ------------------------------------------------------------
# ✅ 5. DELETE BOOK (SOFT DELETE)   (DELETE /books/{id})
# ------------------------------------------------------------
@app.delete("/books/{id}")
def delete_book(id: int):

    book = find_book(id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    # A book that is currently issued must be returned first
    if book.is_issued:
        raise HTTPException(
            status_code=400,
            detail="Book is currently issued, return it before deleting"
        )

    # Soft delete: mark as deleted instead of removing the document
    book.is_deleted = True
    book.deleted_date = now()

    book.save()

    return {
        "message": "Book deleted successfully"
    }

# ------------------------------------------------------------
# ✅ 6. ISSUE A BOOK   (POST /issue-book/{id})  -> sets the due date
# ------------------------------------------------------------
@app.post("/issue-book/{id}")
def issue_book(id: int):

    book = find_book(id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if book.is_issued:
        raise HTTPException(
            status_code=400,
            detail="Book is already issued"
        )

    book.is_issued = True
    book.issued_date = now()
    book.due_date = book.issued_date + timedelta(days=LOAN_DAYS)

    book.save()

    return {
        "message": "Book issued successfully",
        "due_date": book.due_date.isoformat()
    }

# ------------------------------------------------------------
# ✅ 7. RETURN A BOOK   (POST /return-book/{id})  -> calculates the penalty
# ------------------------------------------------------------
@app.post("/return-book/{id}")
def return_book(id: int):

    book = find_book(id)

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if not book.is_issued:
        raise HTTPException(
            status_code=400,
            detail="Book is not issued"
        )

    # Calculate the penalty before the dates are cleared
    days_overdue, penalty = calculate_penalty(book)

    book.is_issued = False
    book.issued_date = None
    book.due_date = None

    book.save()

    return {
        "message": "Book returned successfully",
        "days_overdue": days_overdue,
        "penalty": penalty
    }

# ------------------------------------------------------------
# ✅ 8. GET AVAILABLE BOOKS   (GET /available-books)
# ------------------------------------------------------------
@app.get("/available-books")
def get_available_books():

    books = BookDB.objects(is_deleted=False, is_issued=False)

    data = [book_to_dict(book) for book in books]

    return {
        "count": len(data),
        "data": data
    }

# ------------------------------------------------------------
# ✅ 9. GET ISSUED BOOKS   (GET /issued-books)
# ------------------------------------------------------------
@app.get("/issued-books")
def get_issued_books():

    books = BookDB.objects(is_deleted=False, is_issued=True)

    data = [book_to_dict(book) for book in books]

    return {
        "count": len(data),
        "data": data
    }

# ------------------------------------------------------------
# ✅ 10. SEARCH BOOK BY TITLE   (GET /search-book/{title})
# ------------------------------------------------------------
@app.get("/search-book/{title}")
def search_book(title: str):

    # Case-insensitive partial match on the title
    books = BookDB.objects(is_deleted=False, title__icontains=title)

    data = [book_to_dict(book) for book in books]

    return {
        "count": len(data),
        "data": data
    }

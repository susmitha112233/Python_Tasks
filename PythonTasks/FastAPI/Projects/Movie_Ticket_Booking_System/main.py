"""
Movie Ticket Booking System
===========================
Tech stack : FastAPI (web framework) + SQLite (database, via Python's built-in sqlite3)

How to run
----------
    pip install -r requirements.txt
    uvicorn main:app --reload
Then open http://127.0.0.1:8000/docs to try every endpoint in the Swagger UI.

Requirement -> endpoint map
---------------------------
    POST   /movies                 Add movie                  -> add_movie()
    GET    /movies                 Get all movies             -> get_all_movies()
    GET    /movies/{id}            Get movie by ID            -> get_movie()
    PUT    /movies/{id}            Update movie details       -> update_movie()
    DELETE /movies/{id}            Delete movie               -> delete_movie()
    POST   /book-ticket/{id}       Book movie ticket          -> book_ticket()      ({id} = movie ID)
    POST   /cancel-ticket/{id}     Cancel booked ticket       -> cancel_ticket()    ({id} = booking ID)
    GET    /available-shows        Get available shows        -> available_shows()
    GET    /bookings               Get all bookings           -> get_all_bookings()
    GET    /search-movie/{name}    Search movie by name       -> search_movie()
"""

import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Iterator, Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

# SQLite stores everything in this single file (created automatically on first run).
DB_PATH = "movies.db"


# =============================================================================
# DATABASE SETUP
# =============================================================================
def init_db() -> None:
    """Create the tables if they don't exist yet. Runs once when the app starts."""
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        -- One row per movie show. 'available_seats' goes down on booking and
        -- back up on cancellation, so we never have to count bookings by hand.
        CREATE TABLE IF NOT EXISTS movies (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            title            TEXT    NOT NULL,
            genre            TEXT    NOT NULL,
            language         TEXT    NOT NULL DEFAULT 'English',
            duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
            show_time        TEXT    NOT NULL,            -- ISO-8601 datetime string
            total_seats      INTEGER NOT NULL CHECK (total_seats > 0),
            available_seats  INTEGER NOT NULL CHECK (available_seats >= 0),
            price            REAL    NOT NULL CHECK (price >= 0)   -- price per ticket
        );

        -- One row per booking. Cancelling keeps the row (status = 'CANCELLED')
        -- so we retain a booking history instead of deleting it.
        CREATE TABLE IF NOT EXISTS bookings (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id      INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            customer_name TEXT    NOT NULL,
            seats         INTEGER NOT NULL CHECK (seats > 0),
            total_price   REAL    NOT NULL,               -- seats * movie price at booking time
            status        TEXT    NOT NULL DEFAULT 'CONFIRMED',  -- CONFIRMED / CANCELLED
            booked_at     TEXT    NOT NULL,
            cancelled_at  TEXT                             -- NULL until cancelled
        );
        """
    )
    conn.commit()
    conn.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """
    FastAPI dependency: gives each request its own database connection and
    always closes it afterwards (even if the request fails).
    """
    # check_same_thread=False because FastAPI may run a request's dependency and
    # endpoint in different worker threads.
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row            # lets us read columns by name and use dict(row)
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys unless enabled
    try:
        yield conn
    finally:
        conn.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Startup hook: make sure the database tables exist before serving requests."""
    init_db()
    yield


app = FastAPI(title="Movie Ticket Booking System", lifespan=lifespan)


# =============================================================================
# REQUEST SCHEMAS (Pydantic validates incoming JSON automatically)
# =============================================================================
class MovieCreate(BaseModel):
    """Body for POST /movies - every field is required except language."""
    title: str = Field(min_length=1)
    genre: str = Field(min_length=1)
    language: str = "English"
    duration_minutes: int = Field(gt=0)        # must be positive
    show_time: datetime                        # e.g. "2026-12-25T18:30:00"
    total_seats: int = Field(gt=0)
    price: float = Field(ge=0)


class MovieUpdate(BaseModel):
    """Body for PUT /movies/{id} - every field optional, so partial updates work."""
    title: Optional[str] = Field(default=None, min_length=1)
    genre: Optional[str] = Field(default=None, min_length=1)
    language: Optional[str] = None
    duration_minutes: Optional[int] = Field(default=None, gt=0)
    show_time: Optional[datetime] = None
    total_seats: Optional[int] = Field(default=None, gt=0)
    price: Optional[float] = Field(default=None, ge=0)


class BookingCreate(BaseModel):
    """Body for POST /book-ticket/{id}."""
    customer_name: str = Field(min_length=1)
    seats: int = Field(gt=0, le=10)            # 1 to 10 seats per booking


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def get_movie_or_404(db: sqlite3.Connection, movie_id: int) -> sqlite3.Row:
    """Fetch a movie by ID, or stop the request with a 404 error if it doesn't exist."""
    row = db.execute("SELECT * FROM movies WHERE id = ?", (movie_id,)).fetchone()
    if row is None:
        raise HTTPException(404, f"Movie {movie_id} not found")
    return row


def is_past(show_time: str) -> bool:
    """True if the show's start time has already passed."""
    return datetime.fromisoformat(show_time) < datetime.now()


# =============================================================================
# MOVIE MANAGEMENT  (POST / GET / GET by id / PUT / DELETE)
# =============================================================================
@app.post("/movies", status_code=201)
def add_movie(movie: MovieCreate, db: sqlite3.Connection = Depends(get_db)):
    """POST /movies - Add a new movie/show."""
    # A brand-new show starts with every seat available.
    # The "?" placeholders keep the query safe from SQL injection.
    cur = db.execute(
        """INSERT INTO movies (title, genre, language, duration_minutes, show_time,
                               total_seats, available_seats, price)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (movie.title, movie.genre, movie.language, movie.duration_minutes,
         movie.show_time.isoformat(), movie.total_seats, movie.total_seats, movie.price),
    )
    db.commit()
    # cur.lastrowid is the auto-generated ID of the row we just inserted.
    return dict(get_movie_or_404(db, cur.lastrowid))


@app.get("/movies")
def get_all_movies(db: sqlite3.Connection = Depends(get_db)):
    """GET /movies - List every movie."""
    return [dict(r) for r in db.execute("SELECT * FROM movies ORDER BY id")]


@app.get("/movies/{id}")
def get_movie(id: int, db: sqlite3.Connection = Depends(get_db)):
    """GET /movies/{id} - Fetch one movie (404 if not found)."""
    return dict(get_movie_or_404(db, id))


@app.put("/movies/{id}")
def update_movie(id: int, update: MovieUpdate, db: sqlite3.Connection = Depends(get_db)):
    """PUT /movies/{id} - Update only the fields that were sent."""
    movie = get_movie_or_404(db, id)

    # Keep only the fields the client actually provided.
    changes = update.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(400, "No fields to update")

    # datetime objects must be converted to strings before storing in SQLite.
    if "show_time" in changes:
        changes["show_time"] = changes["show_time"].isoformat()

    # Changing total_seats must keep 'available_seats' consistent:
    #   seats already sold = old total - old available
    #   new available      = new total - seats already sold
    if "total_seats" in changes:
        booked = movie["total_seats"] - movie["available_seats"]
        if changes["total_seats"] < booked:
            raise HTTPException(
                409, f"Cannot reduce seats below the {booked} already booked"
            )
        changes["available_seats"] = changes["total_seats"] - booked

    # Build "col1 = ?, col2 = ?" dynamically. Column names come from the Pydantic
    # model (a fixed whitelist), never from raw user input, so this is safe.
    set_clause = ", ".join(f"{col} = ?" for col in changes)
    db.execute(f"UPDATE movies SET {set_clause} WHERE id = ?", (*changes.values(), id))
    db.commit()
    return dict(get_movie_or_404(db, id))


@app.delete("/movies/{id}")
def delete_movie(id: int, db: sqlite3.Connection = Depends(get_db)):
    """DELETE /movies/{id} - Remove a movie, unless people still hold tickets for it."""
    get_movie_or_404(db, id)

    # Protect customers: refuse to delete a show that has confirmed bookings.
    active = db.execute(
        "SELECT COUNT(*) FROM bookings WHERE movie_id = ? AND status = 'CONFIRMED'", (id,)
    ).fetchone()[0]
    if active:
        raise HTTPException(
            409, f"Cannot delete: {active} active booking(s). Cancel them first."
        )

    # ON DELETE CASCADE (defined in the table) removes old cancelled bookings too.
    db.execute("DELETE FROM movies WHERE id = ?", (id,))
    db.commit()
    return {"message": f"Movie {id} deleted"}


# =============================================================================
# BOOKING OPERATIONS  (book / cancel / list)
# =============================================================================
@app.post("/book-ticket/{id}", status_code=201)
def book_ticket(id: int, req: BookingCreate, db: sqlite3.Connection = Depends(get_db)):
    """POST /book-ticket/{id} - Book seats. {id} is the MOVIE ID."""
    movie = get_movie_or_404(db, id)

    # Can't book a show that has already started or finished.
    if is_past(movie["show_time"]):
        raise HTTPException(400, "This show has already started or finished")

    # Reduce available seats in ONE atomic statement. The WHERE clause makes the
    # update succeed only if enough seats remain, so two people booking at the
    # same moment can never oversell the show.
    cur = db.execute(
        """UPDATE movies SET available_seats = available_seats - ?
           WHERE id = ? AND available_seats >= ?""",
        (req.seats, id, req.seats),
    )
    if cur.rowcount == 0:                      # no row updated -> not enough seats
        db.rollback()
        raise HTTPException(
            409, f"Not enough seats. Only {movie['available_seats']} available"
        )

    # Record the booking; total price = number of seats x ticket price.
    cur = db.execute(
        """INSERT INTO bookings (movie_id, customer_name, seats, total_price, booked_at)
           VALUES (?, ?, ?, ?, ?)""",
        (id, req.customer_name, req.seats, req.seats * movie["price"],
         datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()  # seat update + booking insert are saved together, or not at all
    return dict(db.execute("SELECT * FROM bookings WHERE id = ?", (cur.lastrowid,)).fetchone())


@app.post("/cancel-ticket/{id}")
def cancel_ticket(id: int, db: sqlite3.Connection = Depends(get_db)):
    """POST /cancel-ticket/{id} - Cancel a booking. {id} is the BOOKING ID."""
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (id,)).fetchone()
    if booking is None:
        raise HTTPException(404, f"Booking {id} not found")

    # Flip the status only if it is still CONFIRMED. If rowcount is 0, the booking
    # was already cancelled, which prevents refunding the same seats twice.
    cur = db.execute(
        """UPDATE bookings SET status = 'CANCELLED', cancelled_at = ?
           WHERE id = ? AND status = 'CONFIRMED'""",
        (datetime.now().isoformat(timespec="seconds"), id),
    )
    if cur.rowcount == 0:
        db.rollback()
        raise HTTPException(400, "Booking is already cancelled")

    # Give the cancelled seats back to the show.
    db.execute(
        "UPDATE movies SET available_seats = available_seats + ? WHERE id = ?",
        (booking["seats"], booking["movie_id"]),
    )
    db.commit()
    return dict(db.execute("SELECT * FROM bookings WHERE id = ?", (id,)).fetchone())


@app.get("/available-shows")
def available_shows(db: sqlite3.Connection = Depends(get_db)):
    """GET /available-shows - Upcoming shows that still have free seats, earliest first."""
    rows = db.execute(
        """SELECT * FROM movies
           WHERE available_seats > 0 AND show_time >= ?
           ORDER BY show_time""",
        (datetime.now().isoformat(),),
    )
    return [dict(r) for r in rows]


@app.get("/bookings")
def get_all_bookings(db: sqlite3.Connection = Depends(get_db)):
    """GET /bookings - Every booking (confirmed and cancelled) with its movie title."""
    # JOIN pulls the movie title and show time into each booking row.
    rows = db.execute(
        """SELECT b.*, m.title AS movie_title, m.show_time
           FROM bookings b JOIN movies m ON m.id = b.movie_id
           ORDER BY b.id"""
    )
    return [dict(r) for r in rows]


# =============================================================================
# SEARCH
# =============================================================================
@app.get("/search-movie/{name}")
def search_movie(name: str, db: sqlite3.Connection = Depends(get_db)):
    """GET /search-movie/{name} - Case-insensitive partial match on the title."""
    # '%text%' with LIKE matches the text anywhere in the title.
    rows = db.execute(
        "SELECT * FROM movies WHERE title LIKE ? COLLATE NOCASE ORDER BY id",
        (f"%{name}%",),
    ).fetchall()
    if not rows:
        raise HTTPException(404, f"No movies matching '{name}'")
    return [dict(r) for r in rows]
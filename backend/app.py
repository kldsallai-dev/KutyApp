from flask import Flask, request, jsonify
import psycopg2
from datetime import datetime, timedelta
import socket

app = Flask(__name__)


def get_connection():
    with open("/run/secrets/db_password") as file:
        password = file.read().strip()

    return psycopg2.connect(
        host="db",
        database="kutyapp",
        user="kutyuser",
        password=password,
        connect_timeout=5
    )


def init_db():
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_xact_lock(12345)"
                )

                cur.execute("""
                    CREATE TABLE IF NOT EXISTS bookings (
                        id SERIAL PRIMARY KEY,
                        owner_name VARCHAR(100) NOT NULL,
                        dog_name VARCHAR(100) NOT NULL,
                        booking_date DATE NOT NULL,
                        booking_time TIME NOT NULL,
                        duration INTEGER NOT NULL
                            CHECK (duration IN (30, 60))
                    )
                """)
    finally:
        conn.close()



@app.post("/api/bookings")
def create_booking():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Hibás adatok!"}), 400

    owner_name = data.get("owner_name", "")
    dog_name = data.get("dog_name", "")
    booking_date = data.get("booking_date")
    booking_time = data.get("booking_time")
    duration = data.get("duration")

    if not isinstance(owner_name, str) or not isinstance(dog_name, str):
        return jsonify({"error": "Hibás név!"}), 400

    owner_name = owner_name.strip()
    dog_name = dog_name.strip()

    if not all([owner_name, dog_name, booking_date, booking_time]):
        return jsonify({"error": "Minden mező kitöltése kötelező!"}), 400

    if len(owner_name) > 100 or len(dog_name) > 100:
        return jsonify({"error": "Túl hosszú név!"}), 400

    if type(duration) is not int or duration not in (30, 60):
        return jsonify({"error": "Érvénytelen időtartam!"}), 400

    try:
        start = datetime.strptime(
            f"{booking_date} {booking_time}",
            "%Y-%m-%d %H:%M"
        )
    except (ValueError, TypeError):
        return jsonify({"error": "Hibás dátum vagy időpont!"}), 400

    end = start + timedelta(minutes=duration)

    if start.hour < 8 or end > start.replace(hour=18, minute=0):
        return jsonify({"error": "Foglalás csak 8 és 18 óra között lehetséges!"}), 400

    if start.minute not in (0, 30):
        return jsonify({"error": "Csak félórás kezdési időpontok választhatók!"}), 400

    init_db()
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_xact_lock(67890)"
                )

                cur.execute("""
                    SELECT id FROM bookings
                    WHERE booking_date + booking_time < %s
                    AND booking_date + booking_time
                        + duration * INTERVAL '1 minute' > %s
                """, (end, start))

                if cur.fetchone():
                    return jsonify({
                        "error": "Ez az időszak már foglalt!"
                    }), 409

                cur.execute("""
                    INSERT INTO bookings (
                        owner_name, dog_name,
                        booking_date, booking_time, duration
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    owner_name, dog_name,
                    start.date(), start.time(), duration
                ))

        return jsonify({
            "message": "Sikeres időpontfoglalás!"
        }), 201

    finally:
        conn.close()



@app.get("/api/bookings")
def get_bookings():
    init_db()
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, owner_name, dog_name,
                       booking_date, booking_time, duration
                FROM bookings
                ORDER BY booking_date, booking_time
            """)

            rows = cur.fetchall()

            bookings = []

            for row in rows:
                bookings.append({
                    "id": row[0],
                    "owner_name": row[1],
                    "dog_name": row[2],
                    "booking_date": row[3].isoformat(),
                    "booking_time": row[4].strftime("%H:%M"),
                    "duration": row[5]
                })

        return jsonify(bookings)

    finally:
        conn.close()



@app.delete("/api/bookings/<int:booking_id>")
def delete_booking(booking_id):
    init_db()
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM bookings
                    WHERE id = %s
                """, (booking_id,))

                if cur.rowcount == 0:
                    return jsonify({
                        "error": "A foglalás nem található!"
                    }), 404

        return jsonify({
            "message": "A foglalás sikeresen lemondva!"
        })

    finally:
        conn.close()



@app.get("/api/health")
def health():
    try:
        conn = get_connection()

        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        finally:
            conn.close()

        return jsonify({
            "status": "healthy",
            "container": socket.gethostname()
        }), 200

    except Exception:
        return jsonify({
            "status": "unhealthy"
        }), 503

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3

app = FastAPI()

API_KEY = "2589"

# -----------------------
# CORS (allow frontend)
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Database
# -----------------------
conn = sqlite3.connect("pubs.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS pubs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    lat REAL,
    lng REAL,
    serves INTEGER
)
""")
conn.commit()

# -----------------------
# GET all pubs
# -----------------------
@app.get("/pubs")
def get_pubs():
    cursor.execute("SELECT id, name, lat, lng, serves FROM pubs")
    rows = cursor.fetchall()

    return [
        {
            "id": r[0],
            "name": r[1],
            "lat": r[2],
            "lng": r[3],
            "serves": bool(r[4])
        }
        for r in rows
    ]

# -----------------------
# POST create pub
# -----------------------
@app.post("/pubs")
def add_pub(pub: dict):

    cursor.execute(
        "INSERT INTO pubs (name, lat, lng, serves) VALUES (?, ?, ?, ?)",
        (pub["name"], pub["lat"], pub["lng"], int(pub["serves"]))
    )
    conn.commit()
    return {"status": "saved"}

# -----------------------
# PUT update pub
# -----------------------
@app.put("/pubs/{pub_id}")
def update_pub(pub_id: int, pub: dict):
    cursor.execute("""
        UPDATE pubs
        SET name = ?, lat = ?, lng = ?, serves = ?
        WHERE id = ?
    """, (
        pub["name"],
        pub["lat"],
        pub["lng"],
        int(pub["serves"]),
        pub_id
    ))
    conn.commit()
    return {"status": "updated"}

# -----------------------
# DELETE pub
# -----------------------
@app.delete("/pubs/{pub_id}")
def delete_pub(pub_id: int):
    cursor.execute("DELETE FROM pubs WHERE id = ?", (pub_id,))
    conn.commit()
    return {"status": "deleted"}
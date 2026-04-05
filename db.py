import sqlite3
from datatypes import *



def connect_db():
    return sqlite3.connect("lite.db")


#This function initialisies the Database
def init_db(conn):
    cursor = conn.cursor()


    # 1. Room first — no dependencies
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS room (
                id       INTEGER PRIMARY KEY,
                name     TEXT NOT NULL,
                capacity INTEGER DEFAULT 30,
                type     TEXT DEFAULT 'normal'
            )
        """)

        # 2. Teacher — depends on room
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS teacher (
                id           INTEGER PRIMARY KEY,
                name         TEXT NOT NULL,
                home_room_id INTEGER,
                FOREIGN KEY (home_room_id) REFERENCES room(id)
            )
        """)

        # 3. SchoolClass — depends on room and teacher
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS schoolclass (
                id           INTEGER PRIMARY KEY,
                name         TEXT NOT NULL,
                teacher_id   INTEGER,
                home_room_id INTEGER,
                FOREIGN KEY (teacher_id)   REFERENCES teacher(id),
                FOREIGN KEY (home_room_id) REFERENCES room(id)
            )
        """)

    cursor.execute("""
            CREATE TABLE IF NOT EXISTS subject (
                subject    TEXT,
                subject_id INTEGER PRIMARY KEY,
                PRIMARY KEY (subject, subject_id),
            )
        """)

        # 4. Teacher subjects — which subjects a teacher can teach
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS teacher_subject (
                subject    TEXT,
                subject_id INTEGER,
                teacher_id INTEGER,
                PRIMARY KEY (teacher_id, subject, subject_id),
                FOREIGN KEY (teacher_id) REFERENCES teacher(id),
                FOREIGN KEY (subject_id) REFERNCES subject(id)
            )
        """)
    

        # 5. Lesson requirements — which subjects a class needs and how many hours
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS lesson_requirements (
                id         INTEGER PRIMARY KEY,
                class_id   INTEGER,
                subject_id INTEGER,
                teacher_id INTEGER,
                hours      INTEGER,
                room_type  TEXT DEFAULT 'normal',
                FOREIGN KEY (class_id)   REFERENCES schoolclass(id),
                FOREIGN KEY (subject_id) REFERENCES teacher_subject(id),
                FOREIGN KEY (teacher_id) REFERENCES teacher_subject(teacher_id)
            )
        """)

        # 6. Teacher unavailabilities
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS unavailabilities_teacher (
                teacher_id TEXT,
                day        INTEGER,
                hour       INTEGER,
                PRIMARY KEY (teacher_id, day, hour),
                FOREIGN KEY (teacher_id) REFERENCES teacher(id)
            )
        """)

        # 7. Room unavailabilities
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS unavailabilities_room (
                room_id INTEGER,
                day     INTEGER,
                hour    INTEGER,
                PRIMARY KEY (room_id, day, hour),
                FOREIGN KEY (room_id) REFERENCES room(id)
            )
        """)
    conn.commit()

    print("Database initialised")
    
    return conn



# Below the functions allow to simply add data to the DB

def add_teacher(conn, id, name, home_room_id=None):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO teacher VALUES (?, ?, ?)",
        (id, name, home_room_id)
    )
    conn.commit()

def add_room(conn, id, name, capacity=30, room_type="normal"):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO room VALUES (?, ?, ?, ?)",
        (id, name, capacity, room_type)
    )
    conn.commit()

def add_schoolclass(conn, id, name, teacher_id=None, home_room_id=None):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO schoolclass VALUES (?, ?, ?, ?)",
        (id, name, teacher_id, home_room_id)
    )
    conn.commit()

def add_teacher_unavailability(conn, teacher_id, day, hour):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO unavailabilities_teacher VALUES (?, ?, ?)",
        (teacher_id, day, hour)
    )
    conn.commit()





#Below, the functions allow to simply change data

def update_teacher(conn, id, name=None, home_room_id=None):
    cursor = conn.cursor()
    if name:
        cursor.execute("UPDATE teacher SET name = ? WHERE id = ?", (name, id))
    if home_room_id:
        cursor.execute("UPDATE teacher SET home_room_id = ? WHERE id = ?", (home_room_id, id))
    conn.commit()

def update_room(conn, id, name=None, capacity=None, room_type=None):
    cursor = conn.cursor()
    if name:
        cursor.execute("UPDATE room SET name = ? WHERE id = ?", (name, id))
    if capacity:
        cursor.execute("UPDATE room SET capacity = ? WHERE id = ?", (capacity, id))
    if room_type:
        cursor.execute("UPDATE room SET type = ? WHERE id = ?", (room_type, id))
    conn.commit()

def update_schoolclass(conn, id, name=None, teacher_id=None, home_room_id=None):
    cursor = conn.cursor()
    if name:
        cursor.execute("UPDATE schoolclass SET name = ? WHERE id = ?", (name, id))
    if teacher_id:
        cursor.execute("UPDATE schoolclass SET teacher_id = ? WHERE id = ?", (teacher_id, id))
    if home_room_id:
        cursor.execute("UPDATE schoolclass SET home_room_id = ? WHERE id = ?", (home_room_id, id))
    conn.commit()



#Below, the function allows to remove teacher unavailabilities

def remove_teacher_unavailability(conn, teacher_id, day, hour):
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM unavailabilities_teacher WHERE teacher_id = ? AND day = ? AND hour = ?",
        (teacher_id, day, hour)
    )
    conn.commit()



#below, the functions allow to delete data

def delete_teacher(conn, id):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM teacher WHERE id = ?", (id,))
    conn.commit()

def delete_room(conn, id):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM room WHERE id = ?", (id,))
    conn.commit()

def delete_schoolclass(conn, id):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM schoolclass WHERE id = ?", (id,))
    conn.commit()





# Below, the functions allow to fetch data from the db

def get_teacher(conn, id) -> teacher:
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, home_room_id FROM teacher WHERE id = ?", (id,))
    row = cursor.fetchone()
    if row is None:
        return None
    subjects = get_teacher_subjects(conn, row[0])
    unavailabilities = get_teacher_unavailabilities(conn, row[0])
    return teacher(name=row[1], id=row[0], unavailability=unavailabilities, subjects=subjects, )

def get_all_teachers(conn) -> list[teacher]:
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM teacher")
    return [get_teacher(conn, row[0]) for row in cursor.fetchall()]

def get_teacher_subjects(conn, teacher_id) -> set:
    cursor = conn.cursor()
    cursor.execute("SELECT subject FROM teacher_subjects WHERE teacher_id = ?", (teacher_id,))
    return {row[0] for row in cursor.fetchall()}

def get_teacher_unavailabilities(conn, teacher_id) -> set:
    cursor = conn.cursor()
    cursor.execute("SELECT day, hour FROM unavailabilities_teacher WHERE teacher_id = ?", (teacher_id,))
    return {(row[0], row[1]) for row in cursor.fetchall()}

def get_room(conn, id) -> room:
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, capacity, type FROM room WHERE id = ?", (id,))
    row = cursor.fetchone()
    if row is None:
        return None
    unavailabilities = get_room_unavailabilities(conn, row[0])
    return room(name=row[1], id=row[0], unavailability=unavailabilities, speciality=row[3])

def get_all_rooms(conn) -> list[room]:
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM room")
    return [get_room(conn, row[0]) for row in cursor.fetchall()]

def get_room_unavailabilities(conn, room_id) -> set:
    cursor = conn.cursor()
    cursor.execute("SELECT day, hour FROM unavailabilities_room WHERE room_id = ?", (room_id,))
    return {(row[0], row[1]) for row in cursor.fetchall()}

def get_schoolclass(conn, id) -> schoolclass:
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, teacher_id, home_room_id FROM schoolclass WHERE id = ?", (id,))
    row = cursor.fetchone()
    if row is None:
        return None
    classteacher = get_teacher(conn, row[2]) if row[2] else None
    home_room = get_room(conn, row[3]) if row[3] else None
    lesson_requirements = get_lesson_requirements(conn, id)
    return schoolclass(name=row[1], id=row[0], classteacher=classteacher, room=home_room)

def get_all_schoolclasses(conn) -> list[schoolclass]:
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM schoolclass")
    return [get_schoolclass(conn, row[0]) for row in cursor.fetchall()]

def get_lesson_requirements(conn, class_id) -> list[dict]:
    cursor = conn.cursor()
    cursor.execute(
        "SELECT subject, teacher_id, hours, room_type FROM lesson_requirements WHERE class_id = ?",
        (class_id,)
    )
    return [
        {"subject": row[0], "teacher_id": row[1], "hours": row[2], "room_type": row[3]}
        for row in cursor.fetchall()
    ]



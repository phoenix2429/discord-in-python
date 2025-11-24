import sqlite3
import os
from typing import Optional, List, Tuple, Dict

DB_PATH = os.path.join(os.path.dirname(__file__), "dev.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(seed_sample_user: bool = True):
    """Create the sqlite database and tables if they don't exist."""
    conn = get_conn()
    cur = conn.cursor()
    # users: token (pk), username (unique), password, ip, created, lastjoin, extra
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        token TEXT PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT,
        ip TEXT,
        created REAL,
        lastjoin REAL,
        extra REAL
    )
    """)
    # rooms: name (pk), privacy int, users text (space separated tokens)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS rooms (
        name TEXT PRIMARY KEY,
        privacy INTEGER,
        users TEXT
    )
    """)
    conn.commit()

    if seed_sample_user:
        # insert a sample user if no users exist
        cur.execute("select count(*) as c from users")
        if cur.fetchone()[0] == 0:
            sample_token = 'SAMPLE_TOKEN_000000000000000000000000'
            cur.execute("insert into users values (?,?,?,?,?,?,?)",
                        (sample_token, 'testuser', 'password123', '127.0.0.1', 0.0, 0.0, 0.0))
            conn.commit()
            print('Seeded sample user: username="testuser" password="password123" token=' + sample_token)
    conn.close()


# User helpers

def get_user_by_token(token: str) -> Optional[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select * from users where token=?", (token,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_username(username: str) -> Optional[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select * from users where username=?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def insert_user(token: str, username: str, password: str, ip: str, created: float, lastjoin: float, extra: float = 0.0) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("insert into users values (?,?,?,?,?,?,?)", (token, username, password, ip, created, lastjoin, extra))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def update_user_lastjoin(token: str, lastjoin: float, ip: Optional[str] = None):
    conn = get_conn()
    cur = conn.cursor()
    if ip is not None:
        cur.execute("update users set lastjoin=?, ip=? where token=?", (lastjoin, ip, token))
    else:
        cur.execute("update users set lastjoin=? where token=?", (lastjoin, token))
    conn.commit()
    conn.close()


# Rooms and messages

def get_public_rooms() -> List[str]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select name from rooms where privacy=1")
    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return rows


def get_private_rooms_for_token(token: str) -> List[str]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select name from rooms where privacy=3 and users like '%'||?||'%'", (token,))
    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return rows


def room_exists(name: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("select name from rooms where lower(name)=lower(?)", (name,))
    row = cur.fetchone()
    conn.close()
    return bool(row)


def create_room(name: str, privacy: int, users: Optional[str] = None) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("insert into rooms values (?,?,?)", (name, privacy, users))
        conn.commit()
        # create messages table for the room
        cur.execute(f"CREATE TABLE IF NOT EXISTS '{name}' (token TEXT, message TEXT, time REAL)")
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def delete_room(name: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("delete from rooms where name=?", (name,))
        cur.execute(f"DROP TABLE IF EXISTS '{name}'")
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def update_room(name: str, privacy: int, users: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("update rooms set privacy=?, users=? where name=?", (privacy, users, name))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def insert_message(room: str, token: str, message: str, when: float) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(f"insert into '{room}' values (?,?,?)", (token, message, when))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def get_new_messages(room: str, since: float) -> List[Tuple[str, str, float]]:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(f"select token, message, time from '{room}' where time>=?", (since,))
        rows = [(r[0], r[1], r[2]) for r in cur.fetchall()]
        return rows
    except Exception:
        return []
    finally:
        conn.close()


def get_tokens_for_usernames(usernames: List[str]) -> List[str]:
    conn = get_conn()
    cur = conn.cursor()
    tokens = []
    try:
        for n in usernames:
            if not n or n.strip() == "":
                continue
            cur.execute("select token from users where username=?", (n,))
            row = cur.fetchone()
            if row:
                tokens.append(row[0])
        return tokens
    finally:
        conn.close()


if __name__ == '__main__':
    init_db()
    print('Database initialized at', DB_PATH)

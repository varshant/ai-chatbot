import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path("chatbot.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS conversations(
        id TEXT PRIMARY KEY,
        title TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        status TEXT DEFAULT 'completed',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(conversation_id)
        REFERENCES conversations(id)
        ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()


def create_conversation(title=None):

    conversation_id = str(uuid.uuid4())

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO conversations(id,title)
        VALUES(?,?)
        """,
        (conversation_id, title)
    )

    conn.commit()
    conn.close()

    return conversation_id


def get_conversation(conversation_id):

    conn = get_connection()

    row = conn.execute(
        """
        SELECT *
        FROM conversations
        WHERE id=?
        """,
        (conversation_id,)
    ).fetchone()

    conn.close()

    return row


def list_conversations():

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM conversations
        ORDER BY updated_at DESC
    """).fetchall()

    conn.close()

    return rows


def update_timestamp(conversation_id):

    conn = get_connection()

    conn.execute("""
        UPDATE conversations
        SET updated_at=CURRENT_TIMESTAMP
        WHERE id=?
    """, (conversation_id,))

    conn.commit()
    conn.close()


def update_title(conversation_id, title):

    conn = get_connection()

    conn.execute("""
        UPDATE conversations
        SET title=?
        WHERE id=?
    """, (title, conversation_id))

    conn.commit()
    conn.close()


def save_message(
    conversation_id,
    role,
    content,
    status="completed"
):

    conn = get_connection()

    conn.execute("""
        INSERT INTO messages(
            conversation_id,
            role,
            content,
            status
        )
        VALUES(?,?,?,?)
    """, (
        conversation_id,
        role,
        content,
        status
    ))

    conn.commit()
    conn.close()

    update_timestamp(conversation_id)


def get_messages(conversation_id):

    conn = get_connection()

    rows = conn.execute("""
        SELECT role,
               content,
               status,
               created_at
        FROM messages
        WHERE conversation_id=?
        ORDER BY id
    """, (conversation_id,)).fetchall()

    conn.close()

    return rows


def build_context(
    conversation_id,
    limit=20
):

    conn = get_connection()

    rows = conn.execute("""
        SELECT role,content
        FROM messages
        WHERE conversation_id=?
        ORDER BY id DESC
        LIMIT ?
    """, (
        conversation_id,
        limit
    )).fetchall()

    conn.close()

    rows = list(reversed(rows))

    history = []

    for row in rows:

        role = "model" if row["role"] == "assistant" else "user"

        history.append(
            {
                "role": role,
                "parts": [
                    {
                        "text": row["content"]
                    }
                ]
            }
        )

    return history


def delete_conversation(conversation_id):

    conn = get_connection()

    conn.execute("""
        DELETE FROM conversations
        WHERE id=?
    """, (conversation_id,))

    conn.commit()
    conn.close()
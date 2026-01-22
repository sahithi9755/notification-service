import psycopg2
import os

DB_HOST = os.getenv("POSTGRES_HOST")
DB_PORT = os.getenv("POSTGRES_PORT")
DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")


class IdempotencyStore:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        self._init_table()

    def _init_table(self):
        with self.conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS processed_events (
                    correlation_id TEXT PRIMARY KEY
                );
            """)
            self.conn.commit()

    def is_processed(self, correlation_id: str) -> bool:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM processed_events WHERE correlation_id = %s",
                (correlation_id,)
            )
            return cur.fetchone() is not None

    def mark_processed(self, correlation_id: str):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO processed_events (correlation_id) VALUES (%s) ON CONFLICT DO NOTHING",
                (correlation_id,)
            )
            self.conn.commit()

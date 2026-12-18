import psycopg


class TicketRepo:
    def __init__(self, dsn: str):
        self.conn = psycopg.connect(dsn, autocommit=True)

    def insert(self, subject: str, body: str, team: str, confidence: float) -> int:
        row = self.conn.execute(
            "INSERT INTO tickets (subject, body, team, confidence) VALUES (%s,%s,%s,%s) RETURNING id",
            (subject, body, team, confidence),
        ).fetchone()
        return row[0]

    def get(self, ticket_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT id, subject, team, status FROM tickets WHERE id=%s", (ticket_id,)
        ).fetchone()
        return None if row is None else dict(zip(["id", "subject", "team", "status"], row))

    def update_team(self, ticket_id: int, team: str) -> None:
        self.conn.execute("UPDATE tickets SET team=%s, updated_at=now() WHERE id=%s", (team, ticket_id))

    def stale_open(self, hours: int) -> list[int]:
        rows = self.conn.execute(
            "SELECT id FROM tickets WHERE status='open' AND updated_at < now() - make_interval(hours => %s)",
            (hours,),
        ).fetchall()
        return [r[0] for r in rows]

    def close(self, ticket_id: int) -> int:
        cur = self.conn.execute("UPDATE tickets SET status='closed', updated_at=now() WHERE id=%s", (ticket_id,))
        return cur.rowcount

"""Wallet payload builder."""

from psycopg2.extras import RealDictCursor

from . import db


def response_for_account(account_id: str) -> dict | None:
    with db.connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT bal::text AS bal
                FROM mywallet.wallets
                WHERE account_id = %s
                """,
                (account_id,),
            )
            row = cur.fetchone()
            if not row:
                return None
            bal = row["bal"]

    return {
        "data": {
            "bal": bal,
            "user": {
                "firstName": "",
                "id": "",
                "lastName": "",
            },
            "notifications": {
                "incoming_count": 0,
                "outgoing_count": {
                    "outgoing_payments_count": 0,
                    "outgoing_requests_count": 0,
                },
            },
        }
    }

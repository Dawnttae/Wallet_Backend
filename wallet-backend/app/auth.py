"""Bearer-token parsing, validation, and issuance."""

import hashlib
import hmac
import secrets

from psycopg2.extras import RealDictCursor

from . import db
from .config import TOKEN_TTL_SECONDS


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def bearer_token(headers) -> str | None:
    raw = headers.get("Authorization", "")
    parts = raw.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    token = parts[1].strip()
    return token or None


def account_id_for_token(token: str | None) -> str | None:
    if not token:
        return None
    with db.connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT account_id
                FROM mywallet.auth_tokens
                WHERE token = %s AND expires_at > now()
                """,
                (token,),
            )
            row = cur.fetchone()
            return row["account_id"] if row else None


def account_id_for_refresh_token(refresh_token: str | None) -> str | None:
    if not refresh_token:
        return None
    with db.connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT account_id
                FROM mywallet.auth_tokens
                WHERE refresh_token = %s AND expires_at > now()
                """,
                (refresh_token,),
            )
            row = cur.fetchone()
            return row["account_id"] if row else None


def verify_login(username: str, password: str) -> str | None:
    with db.connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT account_id, password_hash
                FROM mywallet.app_users
                WHERE username = %s OR account_id = %s
                LIMIT 1
                """,
                (username, username),
            )
            row = cur.fetchone()
            if not row:
                return None
            if not hmac.compare_digest(row["password_hash"], sha256_hex(password)):
                return None
            return row["account_id"]


def issue_token(account_id: str) -> dict:
    access_token = "tok_" + secrets.token_urlsafe(24)
    refresh_token = "ref_" + secrets.token_urlsafe(24)
    with db.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO mywallet.auth_tokens
                    (token, refresh_token, account_id, expires_at)
                VALUES
                    (%s, %s, %s, now() + (%s || ' seconds')::interval)
                """,
                (access_token, refresh_token, account_id, TOKEN_TTL_SECONDS),
            )
        conn.commit()
    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "refresh_token": refresh_token,
        "expires_in": TOKEN_TTL_SECONDS,
    }

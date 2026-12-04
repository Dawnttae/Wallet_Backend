"""Environment-driven configuration for the wallet backend."""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/mywallet",
)
HOST = os.getenv("WALLET_BACKEND_HOST", "0.0.0.0")
PORT = int(os.getenv("WALLET_BACKEND_PORT", "8000"))
TEST_ACCOUNT_ID = os.getenv("WALLET_TEST_ACCOUNT_ID", "ACC-001")
TOKEN_TTL_SECONDS = int(os.getenv("WALLET_TOKEN_TTL_SECONDS", "86400"))
ALLOW_TEST_EXCHANGE = os.getenv(
    "WALLET_ALLOW_TEST_TOKEN_EXCHANGE",
    "false",
).lower() in ("1", "true", "yes", "on")

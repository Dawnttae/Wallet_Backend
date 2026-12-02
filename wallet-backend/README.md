# Wallet backend

Small PostgreSQL-backed API for a patched wallet client. It validates the app's bearer token and returns the JSON envelope the client expects from its account-balance call.

## Layout

```text
wallet-backend/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── auth.py          # token validation and issuance
│   ├── config.py        # environment configuration
│   ├── db.py            # PostgreSQL connection helper
│   ├── http_utils.py    # request/response helpers
│   ├── main.py          # server entrypoint
│   ├── server.py        # HTTP routes
│   └── wallet.py        # balance response builder
└── sql/
    ├── 01_schema.sql
    ├── 02_seed.sql
    └── 03_account_response.sql
```

## Setup

Requires Python 3.10+ and PostgreSQL.

```bash
python3 -m pip install -r requirements.txt

cp .env.example .env
set -a
source .env
set +a

psql "$DATABASE_URL" -f sql/01_schema.sql
psql "$DATABASE_URL" -f sql/02_seed.sql

python3 -m app.main
```

The server listens on `http://0.0.0.0:8000` by default.

## Seed data

```text
username: ACC-001
password: testpass
access token: local-access-token-ACC-001
refresh token: local-refresh-token-ACC-001
```

## Endpoints

### Health

```bash
curl http://localhost:8000/health
```

### Issue token

```bash
curl -X POST http://localhost:8000/oauth/token \
  -d 'username=ACC-001&password=testpass'
```

### Refresh token

```bash
curl -X POST http://localhost:8000/oauth/access_token \
  -d 'refresh_token=<refresh_token>'
```

### Account balance

```bash
curl http://localhost:8000/account \
  -H 'Authorization: bearer local-access-token-ACC-001'
```

Response:

```json
{
  "data": {
    "bal": "500000000",
    "user": { "firstName": "", "id": "", "lastName": "" },
    "notifications": {
      "incoming_count": 0,
      "outgoing_count": {
        "outgoing_payments_count": 0,
        "outgoing_requests_count": 0
      }
    }
  }
}
```

Route aliases: `/v1/account`, `/api/account`, `/v1/oauth/token`, `/api/oauth/token`, `/v1/oauth/access_token`, `/api/oauth/access_token`.

## Environment

Copy `.env.example` to `.env` and adjust as needed. Variables are exported as normal shell environment variables; the app does not require a dotenv package.

| Variable | Default |
| --- | --- |
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/mywallet` |
| `WALLET_BACKEND_HOST` | `0.0.0.0` |
| `WALLET_BACKEND_PORT` | `8000` |
| `WALLET_TEST_ACCOUNT_ID` | `ACC-001` |
| `WALLET_TOKEN_TTL_SECONDS` | `86400` |
| `WALLET_ALLOW_TEST_TOKEN_EXCHANGE` | `true` |

Set `WALLET_ALLOW_TEST_TOKEN_EXCHANGE=false` to require an explicit username/password or a valid existing token for `/oauth/token`.

## Scope

This repository contains only the backend. The patched client still needs its API/auth base URLs pointed at this server, then the APK must be rebuilt, signed, installed, and tested with clean app data.

"""HTTP request handler for the wallet backend."""

from http.server import BaseHTTPRequestHandler

from . import auth, wallet
from .config import ALLOW_TEST_EXCHANGE, TEST_ACCOUNT_ID
from .http_utils import first_value, read_values, request_path, send_json

HEALTH_PATHS = {"/health", "/v1/health", "/api/health"}
ACCOUNT_PATHS = {"/account", "/v1/account", "/api/account"}
TOKEN_PATHS = {
    "/login",
    "/oauth/token",
    "/v1/oauth/token",
    "/api/oauth/token",
}
REFRESH_PATHS = {
    "/oauth/access_token",
    "/v1/oauth/access_token",
    "/api/oauth/access_token",
}


class WalletHandler(BaseHTTPRequestHandler):
    server_version = "WalletBackend/1.0"

    def log_message(self, fmt, *args):
        print("[wallet-backend] " + (fmt % args), flush=True)

    def do_OPTIONS(self):
        send_json(self, 200, {"ok": True})

    def do_GET(self):
        try:
            self._handle_get()
        except Exception as exc:
            send_json(self, 500, {"error": "server_error", "detail": str(exc)})

    def do_POST(self):
        try:
            self._handle_post()
        except Exception as exc:
            send_json(self, 500, {"error": "server_error", "detail": str(exc)})

    def _handle_get(self):
        path = request_path(self)

        if path in HEALTH_PATHS:
            send_json(self, 200, {"ok": True})
            return

        if path in ACCOUNT_PATHS:
            token = auth.bearer_token(self.headers)
            account_id = auth.account_id_for_token(token)
            if not account_id:
                send_json(self, 401, {"error": "invalid_or_expired_bearer_token"})
                return
            payload = wallet.response_for_account(account_id)
            if payload is None:
                send_json(self, 404, {"error": "wallet_not_found"})
                return
            send_json(self, 200, payload)
            return

        send_json(self, 404, {"error": "not_found"})

    def _handle_post(self):
        path = request_path(self)
        values = read_values(self)

        if path in TOKEN_PATHS:
            self._handle_token_request(values)
            return

        if path in REFRESH_PATHS:
            self._handle_refresh_request(values)
            return

        send_json(self, 404, {"error": "not_found"})

    def _handle_token_request(self, values: dict) -> None:
        username = first_value(
            values,
            "username",
            "email",
            "managed_user_id",
            "account_id",
        )
        password = first_value(values, "password")

        if username and password:
            account_id = auth.verify_login(username, password)
            if not account_id:
                send_json(self, 401, {"error": "invalid_credentials"})
                return
            send_json(self, 200, auth.issue_token(account_id))
            return

        # Compatibility with the app's oauth/token exchange, which carries an
        # existing bearer token instead of a password.
        existing = auth.bearer_token(self.headers) or first_value(
            values,
            "refresh_token",
            "access_token",
            "subject_token",
            "token",
        )
        account_id = (
            auth.account_id_for_token(existing)
            or auth.account_id_for_refresh_token(existing)
        )
        if not account_id and ALLOW_TEST_EXCHANGE:
            account_id = TEST_ACCOUNT_ID
        if not account_id:
            send_json(self, 401, {"error": "invalid_token_exchange"})
            return
        send_json(self, 200, auth.issue_token(account_id))

    def _handle_refresh_request(self, values: dict) -> None:
        account_id = auth.account_id_for_refresh_token(first_value(values, "refresh_token"))
        if not account_id:
            send_json(self, 401, {"error": "invalid_refresh_token"})
            return
        send_json(self, 200, auth.issue_token(account_id))

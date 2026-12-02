"""Run the local wallet backend with: python3 -m app.main"""

from http.server import ThreadingHTTPServer

from .config import DATABASE_URL, HOST, PORT
from .server import WalletHandler


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), WalletHandler)
    print(
        f"[wallet-backend] listening on http://{HOST}:{PORT} "
        f"(DATABASE_URL={DATABASE_URL})",
        flush=True,
    )
    server.serve_forever()


if __name__ == "__main__":
    main()

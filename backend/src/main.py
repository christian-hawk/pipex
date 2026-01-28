from http.server import BaseHTTPRequestHandler, HTTPServer

try:
    from .config import settings
except ImportError:
    from config import settings


def _parse_cors_origins(value: str) -> list[str]:
    origins = [origin.strip() for origin in value.split(",")]
    return [origin for origin in origins if origin]


ALLOWED_ORIGINS = _parse_cors_origins(settings.CORS_ORIGINS)


class HelloHandler(BaseHTTPRequestHandler):
    def _set_cors_headers(self) -> None:
        if not ALLOWED_ORIGINS:
            return

        request_origin = self.headers.get("Origin")
        if "*" in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", "*")
        elif request_origin and request_origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", request_origin)
            self.send_header("Vary", "Origin")
        else:
            return

        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        body = b"Hello, world!"
        self.send_response(200)
        self._set_cors_headers()
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = HTTPServer(("0.0.0.0", 8000), HelloHandler)
    print("Backend listening on http://0.0.0.0:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()

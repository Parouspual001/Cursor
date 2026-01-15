#!/usr/bin/env python3
import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse, urlencode, urlunparse
from urllib.request import Request, urlopen

DONATION_BASE_URL = os.getenv("DONATION_BASE_URL", "https://donate.palestinecampaign.org/")
PROXY_TIMEOUT_SECONDS = float(os.getenv("PROXY_TIMEOUT_SECONDS", "10"))

DEFAULT_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "User-Agent": "DonationProxy/1.0 (+https://example.local)",
}


def build_upstream_url(base_url: str, query_params: dict) -> str:
    parsed = urlparse(base_url)
    base_query = parse_qs(parsed.query)
    for key, value in query_params.items():
        if value is not None:
            base_query[key] = [value]
    merged_query = urlencode(base_query, doseq=True)
    return urlunparse(parsed._replace(query=merged_query))


class DonationHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "message": "Donation API is running",
                    "endpoints": {
                        "GET /donate": "Proxy donation page HTML",
                    },
                    "query": {
                        "cc": "Optional country code forwarded upstream",
                    },
                },
            )
            return

        if parsed.path == "/donate":
            self._handle_donate(parsed)
            return

        self._send_json(404, {"error": "not_found"})

    def _handle_donate(self, parsed):
        query = parse_qs(parsed.query)
        country_code = query.get("cc", [None])[0]
        upstream_url = build_upstream_url(DONATION_BASE_URL, {"cc": country_code})
        logging.info("Proxying donate request to %s", upstream_url)

        request = Request(upstream_url, headers=DEFAULT_HEADERS, method="GET")
        try:
            with urlopen(request, timeout=PROXY_TIMEOUT_SECONDS) as response:
                body = response.read()
                content_type = response.headers.get("Content-Type", "text/html")
                self.send_response(response.status)
                self.send_header("Content-Type", content_type)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
        except HTTPError as error:
            self._send_json(
                error.code,
                {"error": "upstream_http_error", "status": error.code},
            )
        except URLError:
            self._send_json(502, {"error": "upstream_unavailable"})

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        logging.info("%s - %s", self.address_string(), format % args)


def main():
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    server = ThreadingHTTPServer((host, port), DonationHandler)
    logging.info("Donation API listening on http://%s:%s", host, port)
    server.serve_forever()


if __name__ == "__main__":
    main()

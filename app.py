"""Calculates the price of gift-wrapped items. Amounts are in euro cents."""
import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WRAPPING_CENTS = {"none": 0, "paper": 300, "deluxe": 800}

PORT = int(os.environ.get("PORT", "8082"))
DISCOUNT_PERCENT = int(os.environ.get("DISCOUNT_PERCENT", "0"))


def is_int(value, minimum):
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def quote(data):
    """Return the quote, or raise ValueError if the request is invalid."""
    if not isinstance(data, dict):
        raise ValueError("body must be a JSON object")
    price = data.get("priceCents")
    quantity = data.get("quantity")
    wrapping = data.get("wrapping", "none")
    if not is_int(price, 0):
        raise ValueError("priceCents must be an integer >= 0")
    if not is_int(quantity, 1):
        raise ValueError("quantity must be an integer >= 1")
    if not isinstance(wrapping, str) or wrapping not in WRAPPING_CENTS:
        raise ValueError("wrapping must be one of: " + ", ".join(WRAPPING_CENTS))

    gifts = price * quantity
    wrapping_total = WRAPPING_CENTS[wrapping] * quantity
    discount = gifts * DISCOUNT_PERCENT // 100  # wrapping is not discounted
    return {
        "giftsCents": gifts,
        "wrappingCents": wrapping_total,
        "discountCents": discount,
        "totalCents": gifts + wrapping_total - discount,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok"})
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/quote":
            self.reply(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            result = quote(json.loads(self.rfile.read(length)))
        except ValueError as error:  # includes malformed JSON
            self.reply(400, {"error": str(error)})
        else:
            self.reply(200, result)

    def reply(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    if not 0 <= DISCOUNT_PERCENT <= 100:
        sys.exit("DISCOUNT_PERCENT must be between 0 and 100")
    # Explicit handler: without one, SIGTERM is ignored when running as PID 1.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"wrap-pricing listening on port {PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

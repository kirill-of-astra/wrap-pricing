# wrap-pricing

Calculates the price of gifts including wrapping and the Christmas discount. Called by `order-service`.

## Requirements

| | |
|---|---|
| Language | Python 3.9 or newer |
| Dependencies | None. Standard library only, so there is no `requirements.txt` and no `pip install` |
| Port | `8082`, HTTP |
| Storage | None. Stateless |
| Calls other services | No |

## Configuration

| Variable | Required | Default | Meaning |
|---|---|---|---|
| `PORT` | no | `8082` | Port to listen on (all interfaces) |
| `DISCOUNT_PERCENT` | no | `0` | Discount on gifts (not on wrapping), integer 0-100. An invalid value stops the service at startup |

## Build

No build step. `app.py` is the only file needed at runtime.

## Run

```sh
python app.py
```

## Operations

- **Health:** `GET /health` returns `200 {"status":"ok"}`
- **Logs:** stdout (startup) and stderr (one line per request)
- **Stop:** `SIGTERM`; the process must receive it directly
- **Privileges:** does not need root and writes no files

## API

`POST /quote` returns the price, or `400` if the input is invalid. Wrapping is `none`, `paper` or `deluxe`.

```sh
curl -d '{"priceCents":2000,"quantity":2,"wrapping":"deluxe"}' http://localhost:8082/quote
# {"giftsCents": 4000, "wrappingCents": 1600, "discountCents": 0, "totalCents": 5600}
```

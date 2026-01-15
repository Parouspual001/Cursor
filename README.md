# Cursor

## Donation API proxy

This project provides a tiny HTTP API that proxies the donation page and optionally forwards a `cc` (country code) query parameter.

### Run

```bash
python3 server.py
```

### Endpoints

- `GET /` returns a JSON health response
- `GET /donate?cc=XX` fetches and returns the donation HTML

### Configuration

Set environment variables if needed:

- `DONATION_BASE_URL` (default `https://donate.palestinecampaign.org/`)
- `PORT` (default `8080`)
- `HOST` (default `0.0.0.0`)
- `PROXY_TIMEOUT_SECONDS` (default `10`)

# Market Data Pipeline: contract and operational boundaries

## Source
Public Coinbase Exchange product candles endpoint. Each row provides epoch timestamp, low, high, open, close and volume. Request windows are bounded by a maximum of 300 intervals and retrieval is read-only.

## Validation
- Accepted granularities are 60, 300, 900, 3600, 21600 or 86400 seconds.
- Prices and volume must be nonnegative; OHLC values must be internally consistent.
- The normalization stage deduplicates overlapping timestamps.
- HTTP transient errors are retried with exponential backoff; malformed payloads fail before writing.

## Sink
SQLite table `candles`, with composite primary key `(product_id, timestamp)`. Repeated loads use upsert and avoid duplicate market bars. Timestamp index supports range queries. `ingested_at` measures load recency, not freshness of exchange observations.

## Test and observability
Run `pytest -q` (mocked HTTP, no external calls) and the GitHub Actions test workflow. After a successful execution, the CLI emits JSON including rows written, observation coverage, average close, and volume. Use this report to detect unexpectedly empty windows.

## Limitations
The Coinbase endpoint may omit intervals; this project does not promise guaranteed exchange data completeness, continuously running streaming ingestion, or production-grade alerting.

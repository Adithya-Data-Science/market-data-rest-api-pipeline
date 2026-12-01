"""Failure-path tests: do not silently ingest malformed market data."""
import pytest
from src.pipeline import normalize_candles, validate_candles, CoinbaseExchangeClient

class FakeResponse:
    def __init__(self, payload): self.payload=payload
    def raise_for_status(self): pass
    def json(self): return self.payload

class FakeSession:
    def __init__(self,payload): self.payload=payload
    def get(self,*args,**kwargs): return FakeResponse(self.payload)

def test_malformed_candle_rejected():
    with pytest.raises(ValueError, match="Malformed candle row"):
        normalize_candles("BTC-USD", [[1000, 1, 2]])

def test_negative_volume_rejected():
    rows=normalize_candles("BTC-USD", [[1000, 1, 5, 2, 4, -1]])
    with pytest.raises(ValueError,match="Volume"):
        validate_candles(rows)

def test_unexpected_api_payload_rejected():
    from datetime import datetime,timezone,timedelta
    client=CoinbaseExchangeClient(session=FakeSession({"error":"rate limited"}))
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    with pytest.raises(ValueError,match="Expected a list"):
        client.get_product_candles("BTC-USD",start,start+timedelta(minutes=1),60)

# BTC Ledger Bot

Deterministic paper-trading bot for the Make.fun BTC Ledger protocol. `main.py`
reads one candle JSON object per stdin line and writes one compact decision JSON
object per line. It uses only Python's standard library and does not access files,
networks, wallets, or real trading services at runtime.

Run the bot with `python3 main.py`. Run tests with:

```sh
python3 -m unittest discover -s tests -v
```

The strategy ranks ETH, SOL and RAY using the four most recently completed
candles, makes at most one entry, and applies an 8% trailing stop. See
`STRATEGY.md` for the decision and fill details and `REPORT.md` for experiment
provenance and validation status.

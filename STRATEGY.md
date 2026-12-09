# Strategy

At the first line for each timestamp, the bot ranks ETH, SOL and RAY using only
the four latest closes committed from earlier timestamps. Return is calculated
with integers:

```text
(newest_close - oldest_close) * 1_000_000 // oldest_close
```

Equal returns are ordered ETH, SOL, RAY. If the leading return is positive, the
bot issues one 100% buy on that asset's line. If no positive entry has occurred
by the 32nd observed timestamp, it instead issues one 20% buy for the highest
(least-negative) return. It never rotates, buys again, or re-enters.

There is a single global pending order. It fills at the matching asset's open
only when that asset's candle arrives exactly 900,000 ms after the decision.
If a later timestamp arrives first, the pending order expires. After a buy
fills, the peak is initialized to that fill open and updated with later closes.
An 8% or greater fall from the peak triggers one 100% sell. The official engine
handles end-of-run liquidation.

The strategy is deterministic. Its signals are short-horizon and cannot
anticipate gaps or market conditions in the unseen final window. The fallback
is a trade-eligibility safeguard, not evidence that a declining asset is a good
investment.

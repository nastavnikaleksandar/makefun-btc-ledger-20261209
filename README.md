# BTC Ledger Bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/nastavnikaleksandar/makefun-btc-ledger-20261209/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/nastavnikaleksandar/makefun-btc-ledger-20261209/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A deterministic, standard-library-only Python paper-trading agent for the [Make.fun BTC Ledger: Trade 3 Assets, Keep the Most BTC competition](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4). It processes ETH, SOL and RAY candle data, ranks recent momentum, makes at most one entry, and manages the position with an 8% trailing stop. It performs no network access, wallet operations, or real trades.

## Run

Requires Python 3.13.

```sh
python3 main.py
```

The program reads one candle JSON object per standard-input line and writes one compact decision JSON object per line.

## Test

```sh
python3 -m unittest discover -s tests -v
```

See [STRATEGY.md](STRATEGY.md) for the strategy and fill rules, and [REPORT.md](REPORT.md) for validation and experiment provenance.

Competition: [Make.fun BTC Ledger bounty](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4).

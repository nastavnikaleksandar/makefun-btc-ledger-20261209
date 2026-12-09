import json
import sys


ASSETS = ("ETH", "SOL", "RAY")
BAR_MS = 900_000
HORIZON = 4
FALLBACK_AFTER = 32
STOP_PPM = 80_000
HOLD = {"action": "hold"}


class LedgerBot:
    def __init__(self):
        self.history = {asset: [] for asset in ASSETS}
        self.timestamp = None
        self.step_candles = {}
        self.step_target = None
        self.step_size = 100
        self.steps_seen = 0
        self.order = None
        self.entry_attempted = False
        self.position = None
        self.peak_close = None

    @staticmethod
    def _decimal_price(value):
        if not isinstance(value, str) or not value.isascii():
            return None
        if not value.isdigit() or len(value) > 20:
            return None
        if len(value) > 1 and value[0] == "0":
            return None
        return int(value)

    @classmethod
    def _parse(cls, line):
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            return None
        if not isinstance(row, dict):
            return None
        asset, stamp = row.get("asset"), row.get("t")
        if asset not in ASSETS or type(stamp) is not int or stamp < 0:
            return None
        opening = cls._decimal_price(row.get("open"))
        closing = cls._decimal_price(row.get("close"))
        if opening is None or closing is None:
            return None
        return asset, stamp, opening, closing

    def _return(self, asset):
        closes = self.history[asset]
        if len(closes) < HORIZON:
            return None
        oldest, newest = closes[-HORIZON], closes[-1]
        if oldest == 0:
            return None
        return (newest - oldest) * 1_000_000 // oldest

    def _choose_entry(self):
        ranking = []
        for tie_rank, asset in enumerate(ASSETS):
            result = self._return(asset)
            if result is not None:
                ranking.append((result, -tie_rank, asset))
        if not ranking:
            return
        ranking.sort(reverse=True)
        best_return, _tie_rank, best_asset = ranking[0]
        if best_return > 0:
            self.step_target = best_asset
            self.step_size = 100
        elif self.steps_seen >= FALLBACK_AFTER:
            self.step_target = best_asset
            self.step_size = 20

    def _close_previous_step(self):
        for asset, close in self.step_candles.items():
            closes = self.history[asset]
            closes.append(close)
            if len(closes) > HORIZON:
                del closes[:-HORIZON]

    def _begin_step(self, stamp):
        if self.timestamp is not None:
            self._close_previous_step()
            if self.order is not None:
                expected_time = self.order["time"] + BAR_MS
                if stamp > expected_time:
                    self.order = None
        self.timestamp = stamp
        self.step_candles = {}
        self.step_target = None
        self.step_size = 100
        self.steps_seen += 1
        if not self.entry_attempted:
            self._choose_entry()

    def _fill_at_open(self, asset, stamp, opening):
        if self.order is None:
            return
        order = self.order
        if asset != order["asset"] or stamp != order["time"] + BAR_MS:
            return
        self.order = None
        if order["action"] == "buy":
            self.position = asset
            self.peak_close = opening
        else:
            self.position = None
            self.peak_close = None

    def _maybe_stop(self, asset, stamp, close):
        if asset != self.position:
            return False
        if self.peak_close is None or close > self.peak_close:
            self.peak_close = close
        if self.peak_close == 0:
            return False
        loss = self.peak_close - close
        if loss > 0 and loss * 1_000_000 >= self.peak_close * STOP_PPM:
            self.order = {
                "action": "sell",
                "asset": asset,
                "time": stamp,
            }
            return True
        return False

    def decide(self, line):
        parsed = self._parse(line)
        if parsed is None:
            return HOLD
        asset, stamp, opening, close = parsed

        if self.timestamp is not None and stamp < self.timestamp:
            return HOLD
        if stamp != self.timestamp:
            self._begin_step(stamp)

        self._fill_at_open(asset, stamp, opening)
        if self._maybe_stop(asset, stamp, close):
            self.step_candles[asset] = close
            return {"action": "sell", "pct": 100}

        if (
            self.step_target == asset
            and not self.entry_attempted
            and self.order is None
            and self.position is None
        ):
            self.entry_attempted = True
            self.order = {
                "action": "buy",
                "asset": asset,
                "time": stamp,
            }
            self.step_candles[asset] = close
            return {"action": "buy", "pct": self.step_size}

        self.step_candles[asset] = close
        return HOLD


def main():
    bot = LedgerBot()
    source = sys.stdin.buffer
    destination = sys.stdout
    while True:
        raw = source.readline()
        if not raw:
            break
        answer = bot.decide(raw.decode("utf-8", errors="replace").rstrip("\r\n"))
        destination.write(json.dumps(answer, separators=(",", ":")) + "\n")
        destination.flush()


if __name__ == "__main__":
    main()

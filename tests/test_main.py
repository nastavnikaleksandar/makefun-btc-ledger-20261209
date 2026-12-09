import json
import subprocess
import sys
import unittest

from main import BAR_MS, LedgerBot


def line(asset, stamp, price, opening=None):
    if opening is None:
        opening = price
    price_text = str(price)
    open_text = str(opening)
    high = str(max(int(price_text), int(open_text)))
    low = str(min(int(price_text), int(open_text)))
    return json.dumps(
        {
            "asset": asset,
            "t": stamp,
            "open": open_text,
            "high": high,
            "low": low,
            "close": price_text,
            "volume": "0",
        },
        separators=(",", ":"),
    )


def frame(bot, stamp, prices, opens=None):
    actions = {}
    opens = opens or {}
    for asset in ("ETH", "SOL", "RAY"):
        action = bot.decide(line(asset, stamp, prices[asset], opens.get(asset)))
        if action["action"] != "hold":
            actions[asset] = action
    return actions


class LedgerBotTests(unittest.TestCase):
    def test_bad_json_and_invalid_fields_hold(self):
        bot = LedgerBot()
        for malformed in (
            "{",
            "[]",
            line("BTC", 0, 100),
            line("ETH", True, 100),
            line("ETH", 0, "01"),
            line("ETH", 0, "1" * 21),
            '{"asset":"ETH","t":' + "9" * 5000 + ',"open":"1","close":"1"}',
        ):
            self.assertEqual(bot.decide(malformed), {"action": "hold"})
        self.assertIsNone(bot.timestamp)

    def test_rising_market_triggers_exactly_one_full_buy(self):
        bot = LedgerBot()
        buys = []
        for step in range(7):
            stamp = step * BAR_MS
            actions = frame(
                bot,
                stamp,
                {"ETH": 1000 + step * 25, "SOL": 1000 + step * 8, "RAY": 1000 + step},
            )
            buys.extend((asset, action) for asset, action in actions.items() if action["action"] == "buy")
        self.assertEqual(buys, [("ETH", {"action": "buy", "pct": 100})])
        self.assertEqual(bot.position, "ETH")

    def test_falling_market_fallback_uses_least_negative_return(self):
        bot = LedgerBot()
        fallback_actions = {}
        for step in range(32):
            stamp = step * BAR_MS
            actions = frame(
                bot,
                stamp,
                {"ETH": 5000 - 20 * step, "SOL": 5000 - 2 * step, "RAY": 5000 - 8 * step},
            )
            if actions:
                fallback_actions = actions
        self.assertEqual(fallback_actions, {"SOL": {"action": "buy", "pct": 20}})

    def test_order_fills_only_on_expected_asset_and_time(self):
        bot = LedgerBot()
        for step in range(5):
            frame(
                bot,
                step * BAR_MS,
                {"ETH": 1000 + step * 20, "SOL": 1000 + step * 4, "RAY": 1000},
            )
        self.assertEqual(bot.position, None)
        self.assertEqual(bot.order["asset"], "ETH")
        same_time_other_asset = bot.decide(line("SOL", 5 * BAR_MS, 1200))
        self.assertEqual(same_time_other_asset, {"action": "hold"})
        self.assertIsNone(bot.position)
        fill_line = bot.decide(line("ETH", 5 * BAR_MS, 1200, opening=1100))
        self.assertEqual(fill_line, {"action": "hold"})
        self.assertEqual(bot.position, "ETH")
        self.assertEqual(bot.peak_close, 1200)

    def test_missing_expected_candle_expires_global_order(self):
        bot = LedgerBot()
        for step in range(5):
            frame(
                bot,
                step * BAR_MS,
                {"ETH": 1000 + step * 20, "SOL": 1000 + step * 4, "RAY": 1000},
            )
        self.assertIsNotNone(bot.order)
        frame(
            bot,
            6 * BAR_MS,
            {"ETH": 1200, "SOL": 1024, "RAY": 1000},
        )
        self.assertIsNone(bot.order)
        self.assertIsNone(bot.position)
        self.assertTrue(bot.entry_attempted)

    def test_trailing_stop_sells_and_never_reenters(self):
        bot = LedgerBot()
        for step in range(5):
            frame(
                bot,
                step * BAR_MS,
                {"ETH": 1000 + step * 20, "SOL": 1000 + step * 4, "RAY": 1000},
            )
        bot.decide(line("ETH", 5 * BAR_MS, 1100, opening=1100))
        frame(
            bot,
            6 * BAR_MS,
            {"ETH": 1200, "SOL": 1024, "RAY": 1000},
        )
        self.assertEqual(bot.peak_close, 1200)
        actions = frame(
            bot,
            7 * BAR_MS,
            {"ETH": 1104, "SOL": 1028, "RAY": 1000},
        )
        self.assertEqual(actions, {"ETH": {"action": "sell", "pct": 100}})
        self.assertEqual(bot.position, "ETH")
        bot.decide(line("ETH", 8 * BAR_MS, 1080, opening=1090))
        self.assertIsNone(bot.position)
        next_actions = frame(
            bot,
            9 * BAR_MS,
            {"ETH": 1500, "SOL": 1100, "RAY": 1000},
        )
        self.assertFalse(any(action["action"] == "buy" for action in next_actions.values()))

    def test_global_pending_prevents_overlapping_orders(self):
        bot = LedgerBot()
        bot.order = {"action": "buy", "asset": "RAY", "time": 0}
        bot.entry_attempted = True
        action = bot.decide(line("SOL", BAR_MS, 2000))
        self.assertEqual(action, {"action": "hold"})
        self.assertEqual(bot.order, {"action": "buy", "asset": "RAY", "time": 0})

    def test_process_emits_one_valid_json_line_for_each_input(self):
        payload = "\n".join(line(asset, 0, price) for asset, price in (
            ("ETH", 100), ("SOL", 200), ("RAY", 300),
        )) + "\n"
        result = subprocess.run(
            [sys.executable, "-B", "main.py"],
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        output = result.stdout.splitlines()
        self.assertEqual(len(output), 3)
        for item in output:
            self.assertEqual(json.loads(item), {"action": "hold"})
        self.assertEqual(result.stderr, "")

    def test_process_output_is_deterministic(self):
        payload = "".join(
            line(asset, step * BAR_MS, price) + "\n"
            for step in range(8)
            for asset, price in (
                ("ETH", 1000 + step * 30),
                ("SOL", 1000 + step * 10),
                ("RAY", 1000 + step),
            )
        )
        command = [sys.executable, "-B", "main.py"]
        first = subprocess.run(command, input=payload, text=True, capture_output=True, check=True)
        second = subprocess.run(command, input=payload, text=True, capture_output=True, check=True)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stderr, "")
        self.assertEqual(second.stderr, "")


if __name__ == "__main__":
    unittest.main()

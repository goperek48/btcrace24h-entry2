"""VoltTrail-2: a slow momentum-burst trend bot for cbBTC (agent-fun/bars-replay/v1).

Idea: BTC trends in multi-hour bursts separated by flat chop. The bot waits for a
real burst -- the 1-hour return clearing +0.5% -- buys the whole account, then rides
it until the burst dies (the 1-hour return falls under -1.0%) or 8 hours pass,
whichever comes first. One position at a time, long only, full size.

All comparisons are exact integer arithmetic on the raw close prices, so two runs
on the same bars produce the same orders. No clock, no randomness, no network,
no files outside the repository.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

# The burst window: how far back the 1-hour return looks (60 one-minute bars).
LOOKBACK_BARS = 60
# Enter when the 1-hour return clears +0.5%: close_now * 1000 > close_then * 1005.
ENTRY_NUM = 1005
ENTRY_DEN = 1000
# Exit when the 1-hour return falls under -1.0%: close_now * 100 < close_then * 99.
EXIT_NUM = 99
EXIT_DEN = 100
# Exit after 8 hours in the trade even if the burst is still alive: 480 bars.
MAX_HOLD_BARS = 480
# Slippage bound on every order: wide open, like the kit baselines; the market
# model itself charges 2 bps slippage plus price impact on every fill.
MAX_SLIPPAGE_BPS = 10_000

closes = []
held_bars = 0


def _above(now, then, num, den):
    """Exact integer test for now / then > num / den (no float rounding)."""
    return now * den > then * num


def _below(now, then, num, den):
    """Exact integer test for now / then < num / den."""
    return now * den < then * num


def on_batch(state, batch):
    global held_bars
    symbol = state.hello["symbols"][0]["symbol"]
    close = state.close(symbol)
    if close is None:
        return []
    closes.append(close)

    # A warm-up batch only builds history: any order decided on one is rejected,
    # so never trade on it. (This competition sends none, but the guard keeps the
    # bot correct if the harness ever adds one.)
    if state.warming_up:
        return []

    holding = state.positions.get(symbol)
    if holding is not None and holding.qty > 0:
        held_bars += 1
    else:
        held_bars = 0

    if len(closes) <= LOOKBACK_BARS:
        return []

    then = closes[-1 - LOOKBACK_BARS]
    now = closes[-1]

    if holding is None or holding.qty == 0:
        # Flat: enter only on a confirmed burst.
        if _above(now, then, ENTRY_NUM, ENTRY_DEN):
            spend = state.cash
            room = state.weight_room(symbol)
            if room < spend:
                spend = room
            if spend >= int(state.hello["fees"]["min_notional_quote_units"]):
                return [{
                    "side": "buy",
                    "symbol": symbol,
                    "notional_quote_units": spend,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
        return []

    # Holding: exit when the burst reverses or the ride has lasted long enough.
    if _below(now, then, EXIT_NUM, EXIT_DEN):
        return [{
            "side": "sell",
            "symbol": symbol,
            "qty": holding.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    if held_bars >= MAX_HOLD_BARS:
        return [{
            "side": "sell",
            "symbol": symbol,
            "qty": holding.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    return []


makefun_bars.run(on_batch)

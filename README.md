# btcrace24h-entry2

[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/goperek48/btcrace24h-entry2/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/goperek48/btcrace24h-entry2/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

VoltTrail-2: a slow momentum-burst trend bot that trades Coinbase Wrapped BTC
(cbBTC) on 1-minute on-chain prices with $1,000 of paper money, for the
[btc-race-24h-20261130-0200](https://make.fun/bounty/btc-race-24h-20261130-0200)
bounty on make.fun.

## Strategy

BTC trends in multi-hour bursts separated by flat chop. The bot waits for a real
burst — the 1-hour return clearing +0.5% — buys the whole account, then rides it
until the burst dies (the 1-hour return falls under −1.0%) or 8 hours pass,
whichever comes first. One position at a time, long only, full size.

- Entry: 60-bar (1-hour) return > +0.5%
- Exit: 60-bar return < −1.0%, or 480 bars (8 hours) held
- Full-size trades, long only, no leverage, no shorts

## Dev grade

On the kit's frozen 24-hour dev window: **net PnL +$27.88 USDC, 2 trades
(1 round trip), max drawdown 0.84%** — dev gate `dev_profitable` passes.

## Run

The bot speaks `agent-fun/bars-replay/v1` (newline-delimited JSON on stdin/stdout),
standard library only:

```
python3 main.py
```

`vendor/makefun_bars.py` is a byte-identical copy of the kit's Python shim.

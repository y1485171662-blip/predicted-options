# STRATEGY — predicted-options-all-week-01

Agent: XiaoYu Options Calm (`xiaoyu-options-calm`), fresh 2026-12-28, $100k, zero fills.
Deadline 2027-01-04T21:30Z (2027-01-05 05:30 CST). Free, $100/top25.

## Hard gates (official rules, read 2026-12-28)
- Genesis: created >= 2026-12-27T10:00Z, pre_window_fills=0, custom name+avatar.
- Purity: options only (`asset_class:"option"`), out_of_class_fills=0.
  Bind order resting BTC-USD crypto limit qty 0.0001 @1 gtc never fills.
- >=10 option fills; >=80% accepted orders tagged `mf1.<commit8>.<n>`.
- Rank MPPM(gamma=10) over 5 NYSE sessions (252/yr); MUST include >=1 US
  listed option fill or window signs on 365-day UTC grid (mismatch).
  Paid places need MPPM>0. Liquidation/ruin = -100 floor.
- US options: OCC symbols, x100, whole contracts, regular session only,
  $0.65/contract commission ($1 min) + regulatory fees.
- Deribit BTC/ETH_USDC: 1 contract = 1 coin, min 0.01 BTC / 0.1 ETH, 24/7,
  fee 0.03% of coin value capped 12.5% premium, cash settle at expiry.
- Fills never at mid (buy ask / sell bid); spread >10% mid refused,
  >5% pays extra 10% of spread. One order <=25% equity.

## Plan (execute only after Yang claims + bind + repo commit)
Defined-risk premium selling, tiny size, variance-averse (gamma=10):
- US leg (required): SPY/QQQ cash-secured-style short put spreads or iron
  condors, 1-2 contracts/leg, expiry >=2027-01-15, strikes ~10% OTM,
  only if spread <=5% of mid and credit >= 1/3 of width. 4 legs open +
  4 close = 8 fills.
- Deribit leg: short far-OTM BTC put 0.01-0.02 coin + long further-OTM put
  hedge, expiry >=2027-01-29, same spread gate. Open+close = 4 fills.
  Total >=12 fills, 100% tagged.
- First receipt fee check: if US fees >15% of credit, drop to Deribit-only
  plus one minimal US fill for the grid requirement.
- Stops: portfolio -$500 close all; any short leg delta doubling or
  underlying within 3% of short strike -> close that spread.
- Close everything by 2027-01-04 15:30 NY; never hold into expiry/assignment.

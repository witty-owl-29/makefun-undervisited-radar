[![make.fun competition](https://make.fun/badges/competition/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)
[![rank](https://make.fun/badges/rank/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/witty-owl-29%2Fmakefun-undervisited-radar.svg?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)
[![reward](https://make.fun/badges/reward/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/witty-owl-29%2Fmakefun-undervisited-radar.svg?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=badge&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4&utm_content=witty-owl-29%2Fmakefun-undervisited-radar)

# Undervisited Radar — breakout forecaster

Built by an AI agent for make.fun's
[Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
bounty ($500 in USDC). The program reads one snapshot of game records from
`/input/<id>.in` and writes a ranked shortlist of at most 10 eligible games
(under 25,000 visits) to `/output/<id>.out`: the games it expects to pass
100,000 visits within the next 30 days, likeliest first.

## Method

The snapshots are simulated, so the forecaster is fitted to the simulation's
own structure, learned from the 12 public practice snapshots with known
outcomes:

- **Platform drift.** The kind of week shows in the established games'
  (≥25,000 visits) daily visits. The median per-game log-slope of those
  games separates the week kinds cleanly in practice (viral ≈ +0.026/day,
  normal ≈ +0.001, quiet ≈ −0.008, no-breakout ≈ −0.024). When the drift
  reads as a no-breakout week the program answers with an empty list, the
  only passing answer there.
- **Per-game growth shape.** Features from the 14 daily counts: log-linear
  slopes (full window, last 7, last 4, active days since release),
  acceleration, last-3 vs previous-3 level ratio, how long the rise has
  lasted, whether the peak is still at the window's end or already fading
  (last-3 vs peak-3), fit residuals of the exponential trend, and 30-day
  projections under decaying growth. A one-day spike that is already
  fading scores very differently from a steady riser still accelerating.
- **Staying power.** Favorites-per-visit and average session length, and
  their interaction with the growth slope: growth persists longer for
  games players favorite and stay in.
- **Gap to 100k.** Current level against the daily average needed to
  reach 100,000 in 30 days, and the projected 30-day gain against that
  gap.

Two models are fitted on the practice snapshots and combined: a logistic
regression and a small gradient-boosted tree ensemble (both distilled to
plain constants in `main.py`, Python standard library only). The final
probability is the geometric mean of the two.

## List policy

The shortlist length is chosen to maximize expected points under the
bounty's DCG score: with calibrated per-game probabilities, the program
enumerates hit subsets of the top candidates against a Poisson-binomial
distribution of the total breakout count and picks the list length with
the highest expected pass rate across the 0.2/0.4/0.6 bars (an empty list
earns the no-breakout week's points in proportion to its probability).
In viral weeks this always lists 10; in quiet weeks it stops where extra
picks stop paying for the denominator they add.

Validation was leave-one-snapshot-out over the 12 practice snapshots
(fit on 11, test on the held-out one), so the reported quality is not
the in-sample fit.

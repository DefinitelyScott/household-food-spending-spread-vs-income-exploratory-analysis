# Household food spending: does its spread really grow with income?

In 1857 Ernst Engel collected the budgets of 235 Belgian working-class
households. A scatter of food spending against income from that survey is one
of the best-known pictures in statistics: the points fan out, so richer
households look far less predictable than poorer ones.

This repository asks one narrow question of that data: **is the fan a real
difference in how richer households behave, or is it mostly what ordinary
percentage variation looks like when you measure it in francs?** A household
that is 10% off the line is 35 francs off at the bottom and 100 francs off at
the top, with no difference in behaviour at all.

This is a careful re-check of a textbook example on a bundled dataset, not a
discovery. That a log transform tames this kind of spread is standard advice.
The point here is to measure how much of the fan it removes, and how sure we
can be about what is left.

## Headline finding

**Mostly the scale, but not entirely.** Split the households into five
equal-sized income groups and compare how scattered the richest group is with
the poorest group:

| Spread around the fitted line, richest group / poorest group | ratio | 95% bootstrap interval |
| --- | --- | --- |
| Measured in francs | **4.69** | 3.04 to 6.16 |
| Measured in logs (percentage terms) | **1.42** | 1.07 to 1.82 |

In francs the richest fifth is 4.7 times as scattered as the poorest fifth. In
percentage terms it is 1.4 times as scattered. So most of the famous fan is a
matter of units, and a smaller leftover remains.

![Spread by income group on both scales](outputs/fig2_spread_by_income_group.png)

Three things about the leftover:

1. **It sits in the richest fifth only.** In logs the spread is flat across the
   first four groups (0.119 to 0.132) and then steps up to 0.172.
2. **It is weakly established.** The interval (1.07 to 1.82) only just excludes
   1.0, "no fan". A second check that uses every household instead of two
   groups agrees in direction but is also modest: the rank correlation between
   income and the size of a household's log residual is +0.147 (permutation
   p = 0.0257), against +0.376 (p = 0.0001) in francs.
3. **It leans on a few households.** Removing the three households furthest
   from the line takes the log ratio from 1.42 to 1.25 (see the table below).

The honest summary: the fan is mostly an artefact of measuring in francs, and
there is suggestive but not solid evidence that the richest households vary a
little more even in percentage terms.

![The same households in francs and in logs](outputs/fig1_francs_vs_logs.png)

## Supporting numbers

Engel's law itself holds in this sample. The income elasticity of food spending
is **0.856** (95% bootstrap interval 0.806 to 0.907): a household with 10% more
income spends about 8.6% more on food. Because that is below 1, food's share of
income falls as income rises, from 70.3% in the poorest fifth to 59.2% in the
richest.

| Income group | Households | Median income (francs) | Food share of income | Spread in francs | Spread in logs |
| --- | --- | --- | --- | --- | --- |
| poorest | 47 | 503 | 70.3% | 44.8 | 0.121 |
| 2 | 47 | 690 | 66.4% | 53.6 | 0.119 |
| 3 | 47 | 884 | 67.1% | 74.6 | 0.132 |
| 4 | 47 | 1079 | 64.8% | 88.6 | 0.131 |
| richest | 47 | 1541 | 59.2% | 210.0 | 0.172 |

"Spread" is the standard deviation of the residuals within the group. A spread
of 0.121 in logs means households are typically about 12% above or below what
the line predicts for their income.

![Food share against income](outputs/fig3_food_share.png)

## How much to trust it

The same three numbers under other reasonable choices:

| Specification | Households | Elasticity | Fan ratio, francs | Fan ratio, logs |
| --- | --- | --- | --- | --- |
| 5 income groups, all households (primary) | 235 | 0.856 | 4.69 | 1.42 |
| 3 income groups | 235 | 0.856 | 3.57 | 1.33 |
| 4 income groups | 235 | 0.856 | 4.32 | 1.36 |
| 10 income groups | 235 | 0.856 | 7.20 | 1.63 |
| exact duplicate rows removed | 232 | 0.853 | 4.76 | 1.43 |
| richest household removed | 234 | 0.869 | 4.13 | 1.39 |
| worst-fitting household removed | 234 | 0.868 | 4.47 | 1.31 |
| 3 worst-fitting households removed | 232 | 0.883 | 3.54 | 1.25 |

What is stable: the ordering. In every row the fan in francs is at least 2.6
times the fan in logs, and the log ratio stays between 1.25 and 1.63. What is
not stable: the exact size. More groups means more extreme groups and bigger
ratios (with 10 groups each has only 23 or 24 households, so that row is the
noisiest). Quote the range, not one number.

## Run it

Requires Python 3.11 or newer. The data ships inside statsmodels, so nothing is
downloaded.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analysis.py      # prints every number above, writes outputs/
.venv/bin/python -m pytest -q     # 50 tests, well under a minute
```

`analysis.py` is seeded and takes a few seconds. It writes the three figures,
`income_groups.csv`, `sensitivity.csv` and `results.json` to `outputs/`.
`tests/test_reported_findings.py` fails if any number in this README stops
matching what the code produces.

## Layout

| Path | What it holds |
| --- | --- |
| `analysis.py` | The one command that reproduces everything |
| `src/engel_spread/data.py` | Loading and validation |
| `src/engel_spread/metrics.py` | Elasticity, income groups, spread and fan ratio |
| `src/engel_spread/resampling.py` | Bootstrap intervals and the permutation test |
| `src/engel_spread/sensitivity.py` | The alternative specifications |
| `src/engel_spread/figures.py`, `report.py` | Figures, output files, printed summary |
| `DESIGN_NOTES.md` | Why each choice was made and what was considered instead |

## Limitations

- **One old, narrow sample.** 235 working-class Belgian households in 1857. It
  says nothing directly about other places, classes or centuries.
- **Two columns only.** Household size is not recorded. Larger households
  plausibly earn more and eat more, so the elasticity mixes the effect of
  income with the effect of having more mouths to feed.
- **The richest group is not like the others.** It spans incomes from 1,246 to
  4,958 francs, a fourfold range, while the poorest spans 377 to 588. One
  straight line may fit that wide stretch less well, and some of the leftover
  fan could be poor fit and not extra variability. This analysis does not
  separate the two.
- **The fan ratio uses only the two end groups** and depends on how many groups
  there are. The rank-correlation check uses every household but measures
  direction, not size.
- **The uncertainty estimates are approximate.** Percentile bootstrap intervals
  can be slightly off for ratios in a sample this size, and the permutation test
  treats residuals from a fitted line as if they were raw observations.
- **Three rows are exact duplicates of other rows.** They may be coincidences
  or copying errors in the historical record. They are kept, and removing them
  changes nothing material (table above).
- **Descriptive only.** Nothing here shows that income causes anything.

## Data

`statsmodels.datasets.engel`: annual income and annual food expenditure, in
Belgian francs, for 235 households. statsmodels lists it as public domain. It
was used in Koenker and Bassett (1982), "Robust Tests of Heteroscedasticity
based on Regression Quantiles", Econometrica 50, 43-61, and is distributed with
Roger Koenker's `quantreg` package for R.

## License

MIT. See [LICENSE](LICENSE).

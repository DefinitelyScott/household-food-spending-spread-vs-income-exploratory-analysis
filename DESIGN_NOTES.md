# Design notes

These notes explain why the analysis is built the way it is, what was considered
and rejected, and what a sceptical reader is likely to ask. Read this before
talking about the project.

## The question, and why this one

Engel's scatter is the standard picture of "heteroscedasticity": spread that
changes along the x axis. Most treatments stop at "it fans out, take logs". This
project asks the follow-up that a working analyst actually needs answered: how
much of the fan does the log scale remove, and is anything left?

It matters outside 1857. Any "amount against size" data has this shape: spend
against income, revenue against headcount, claims against premium. If you look
only at raw units you will conclude that big accounts are erratic. Often they
are just big.

## What the two scales mean

- **Francs.** Fit a straight line to food spending against income. A residual
  is how many francs a household is above or below the line.
- **Logs.** Fit a straight line to log(food) against log(income). A residual is
  now, approximately, a percentage: 0.10 means about 10% above the line.

If households differ from the line by similar percentages at every income, the
spread in logs is flat and the spread in francs grows with income. That is the
"it is only the units" explanation. The analysis measures how close the data
come to it.

A side benefit of the log-log line: its slope is the income elasticity, so the
same fit also answers whether Engel's law holds (slope below 1).

## Key decisions

**Measure the fan as a ratio of two standard deviations.** Sort households by
income, cut into five equal groups, take the standard deviation of residuals in
each, and divide richest by poorest. The appeal is that anyone can read it:
"4.7 times as scattered". The cost is that it ignores the three middle groups
and depends on the number of groups. Both costs are handled openly: the middle
groups are in the README table and figure, and the sensitivity table varies the
group count.

**Add one check that uses every household.** The Spearman correlation between
income and the absolute size of each residual. It does not depend on grouping.
It answers "is there a trend" and not "how big", so it supports the ratio and
does not replace it.

**Equal-sized groups by sorting, not `pandas.qcut`.** `qcut` computes cut
points and fails when two cut points coincide. Bootstrap resamples contain many
repeated households, so that would happen. Sorting and splitting into blocks
always works and is easy to explain. Ties are broken by row order, which is
arbitrary but deterministic. One tie does straddle a boundary in the real data
(three identical rows at 953 francs).

**Bootstrap the whole pipeline.** Each resample redraws 235 households with
replacement and then redoes both line fits and the grouping. Resampling only
the final residuals would understate the uncertainty, because the fitted lines
and the group boundaries are themselves estimates.

**Percentile intervals.** The simplest bootstrap interval: the 2.5th and 97.5th
percentiles of the 5,000 resampled values. Easy to defend line by line. More
refined versions exist (BCa) and would matter most for the ratios, which have
skewed distributions. That is stated as a limitation.

**Permutation p-value for the trend.** Shuffle one ranking 10,000 times and
count how often the shuffled correlation is as large as the real one. No
distributional assumptions and no lookup tables. The caveat: residuals from a
fitted line are not perfectly exchangeable, so the p-value is approximate.

**Fixed seed (1857) and pinned dependencies.** Every number in the README is
exactly reproducible, and a test compares the README text against a fresh run.

**NumPy for the line fit.** `np.polyfit` with degree 1 is ordinary least
squares. statsmodels is used only as the source of the data. Pulling in its
regression machinery for a two-parameter fit would add output nobody reads.

**Keep the three duplicate rows.** There is no way to know from this file
whether they are real coincidences or copying errors. The default is to leave
the published data alone and show that removing them changes nothing.

**Five groups as the primary specification.** Fifths are the conventional way
to describe an income distribution and give 47 households per group, enough for
a standard deviation to be reasonably steady. Three, four and ten are shown
beside it.

## Alternatives considered

- **Quantile regression.** This is what the dataset is famous for (Koenker and
  Bassett). Fit lines for the 10th and 90th percentiles and see whether they
  diverge. It is the more complete tool, and the right next step. It was left
  out to keep every line of the method explainable without specialist
  background.
- **A formal heteroscedasticity test (Breusch-Pagan, White).** These give a
  p-value for "is the spread constant" and no sense of size. With 235 points in
  francs the answer is obviously no. The interesting quantity is how much, on
  each scale.
- **Modelling the food share directly** (share against log income, the
  Working-Leser form). Useful for the elasticity question, but it changes what
  "spread" means and would blur the francs-versus-logs comparison.
- **Dropping outliers by rule.** Rejected as a primary choice: two or three
  households drive part of the result, and silently removing them would hide
  that. They are removed only in clearly labelled sensitivity rows.

## What the result does and does not show

Shows: in this sample the fan shrinks from about 4.7 to about 1.4 when spread
is measured in percentage terms, and the ordering survives every alternative
specification tried.

Does not show: that richer households are truly more variable. The leftover is
confined to one group, its interval nearly touches 1, and that group covers a
fourfold income range in which a single straight line may simply fit worse.

## Questions to expect

- *Why does taking logs shrink the fan?* Because logs turn equal percentage
  differences into equal distances. A 10% miss is the same size at 400 francs
  and at 4,000.
- *Is 1.42 significantly different from 1?* The 95% interval is 1.07 to 1.82,
  so narrowly yes by that yardstick, but it drops to 1.25 without three
  households. "Suggestive" is the fair word.
- *Why not just report a p-value from a standard test?* It would answer
  "is there any fan" and the useful question is "how much, on which scale".
- *Why is the elasticity interval so much tighter than the ratio intervals?* A
  slope uses all 235 households. A ratio of two group standard deviations uses
  94 and standard deviations are noisy.
- *Could household size explain the elasticity?* Yes, in part. It is not in the
  data, which is the main limitation on reading 0.856 as a pure income effect.

## What to do next

1. Quantile regression in logs: do the 10th and 90th percentile lines stay
   parallel?
2. Check whether a gentle curve in the log-log fit removes the leftover in the
   richest group.
3. BCa bootstrap intervals for the two ratios.
4. Repeat on a modern household budget survey that records household size.

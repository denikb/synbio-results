## Overview

Growth of the same strains in a 24-well plate on a Tecan Spark: OD600 every
5 min for 19.9 h at 30 °C, blank-corrected against a medium-only well that
stayed flat (drift −0.0016 OD). The four constructs of every group occupy
one well each and construct #1 (pSyn1-GFP) a second, next to the parental
strains BY4741 (two wells) and YDK901-1 (one). The time course of the group 3
wells is in Table 1.

## Fitting the exponential phase

Growth rate µ is fitted to ln OD over the exponential phase (corrected OD
0.05–0.8, the contiguous run of 2 h windows keeping ≥ 90% of the steepest
slope). All 23 fits have R² ≥ 0.999. These are plate-reader ODs, comparable
within the plate but not with cuvette or flask values.

## Group 3

Doubling times are **78–83 min**: pSyn1-GFP 79.6 and 78.3 min (two wells),
pTEF-GFP 78.1, pTEF-RFP 80.4 and pSyn2-RFP 83.0 min (Figures 1–2;
Table 2).

## No effect of the construct on growth

Averaged over the four groups, the constructs span 79.8–82.0 min, a range of
2.2 min. Duplicate wells of one strain differ by 0.5–4.0 min, and the BY4741
duplicate by 1.5 min, so the differences between constructs are within
well-to-well noise (Table 3).

## No burden signal

Growth does not follow expression. Within each colour — the only comparison the
arbitrary units allow — the stronger promoter grows no slower: pTEF-GFP (78.1
min) against pSyn1-GFP (78.9), and pTEF-RFP (80.4) against pSyn2-RFP (83.0).
Group 3's weakest construct, pSyn1-GFP at 0.228× pTEF1 and 7× over background,
is also its second fastest, behind pTEF-GFP.

## Comparison between groups

Mean doubling times are G1 80.3, G2 84.0, G3 79.9 and G4 79.7 min. G2 is
about 4 min slower across all four of its constructs, which points to
inoculum or handling, not to a promoter (Figure 3).

## Support for the flow ratio

P assumes that the synthetic and TEF1 strains dilute their reporter at the
same rate. Within group 3 the doubling times of each pair differ by about 1%
(green) and 3% (red), far less than the 3–4-fold difference in promoter
activity.

## Parental strains

BY4741 doubles in 85.7 and 84.3 min, at or beyond the slow end of the
constructs — G2's pSyn2-RFP well matches it at 85.7 — while YDK901-1 doubles in
78.0 min, among the fastest (Figure 4).

## Methods

**Measurement.** Cultures were grown in a 24-well plate in a Tecan Spark
plate reader at 30 °C with linear shaking, and OD600 was read every 5 min
for 19.9 h (run started 08 Dec 2026). Rows A–D hold constructs #1–#4 and
columns 1–4 groups G1–G4, one well each. Construct #1 (pSyn1-GFP) has a
second well for every group (C5, C6, D5, D6). BY4741 is in A5 and A6,
YDK901-1 in B5, and B6 holds medium only. The plate layout and the readings
were taken straight from the exported workbook by our own script.

**Blank correction.** At every time point the reading of the medium well was
subtracted from every other well. The medium well itself drifted by only
−0.0016 OD over the run, so it is a stable blank.

**Fitting band.** Growth rates were fitted only where the corrected OD lies
between 0.05 and 0.8. The wells started just 0.003–0.027 OD above the
blank, so early readings are mostly noise. At the top, a 24-well plate has a
short light path and the reading stops rising in proportion to cell density
(the wells finished at OD 1.4–1.8), which would flatten the fitted rate. If a
well left and re-entered the band, its longest continuous stretch was used.

**Finding the exponential phase.** The exponential phase was found from the
data, not set by hand. A 2 h window (24 readings) was slid along ln(OD),
fitting a straight line by least squares at each position. Windows with
R² ≥ 0.99 and a positive slope count as exponential, and the steepest of
them gives the maximal rate $\mu_\text{max}$. The phase is the continuous run
of windows around the steepest one that keeps at least 90% of that slope,
and µ is refitted by linear regression of ln(OD) on time over every reading
in that run. The doubling time is ln 2 / µ. In all 23 wells the phase falls
between about 1.5 and 8.8 h, and every fit has R² ≥ 0.999. The fitted
intervals are the bold segments in Figures 1 and 4.

**Comparing constructs.** Only construct #1 and BY4741 were plated in
duplicate, so there are too few wells for a statistical test between
constructs. Instead, the difference between duplicate wells of the same
strain (0.5–4.0 min) is used as the noise floor, and a difference between
constructs or groups is only called real if it clearly exceeds it. Group and
construct means are plain means over wells.

**Software.** Python with numpy, pandas and scipy (`analyze_growth.py`). The
same script writes the figures and tables on this page.

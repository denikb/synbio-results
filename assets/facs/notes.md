## Overview

Flow cytometry of the four group 3 strains, two tubes each: pSyn1 and pTEF1
driving our GFP, and pSyn2 and pTEF1 driving our RFP. All 50 tubes of the
course were acquired in one session on a BD FACSCanto (09 Dec 2026) at
identical detector voltages, so ratios within the run need no bead
calibration. Events were gated for boundary hits, singlets (FSC-H/FSC-A),
the densest 50% of the scatter plane and carryover (Figure 1). The
background is YDK901-1, whose scatter matches the constructs better than
BY4741's. Promoter activity **P** is each synthetic construct's
background-corrected median divided by that of the same group's TEF1
construct in the same colour, which cancels the reporter.

## Reporters

On the identical TEF1 construct, group 3's GFP gives 3,160 a.u., 8% of the
brightest group's, and its RFP 2,390 a.u., 5% of the brightest. Group 3's
reporters are the dimmest of the course in both colours. That is a result
about reporter design, and dividing by TEF1 removes it from P (Figure 2;
Table 1).

## Promoter strength

The single-cell distributions of the group 3 tubes are in Figures 3–4. pSyn1
reaches **0.228× pTEF1** in green (tubes 0.221 and 0.235) and pSyn2
**0.315× pTEF1** in red (0.307 and 0.324). Both synthetic promoters are weaker
than TEF1, and both are the strongest of the course: the other groups reach
0.047–0.071× in green and 0.081–0.131× in red (Figures 5–6; Table 2).

## Agreement with microscopy

Microscopy gave 0.20× (0.23× after TagBFP normalisation) in green and 0.34× in
red (see the Fluorescence microscopy page). Two instruments and two
statistics (per-cell mean against population median) give the same answer.

## Expression noise

CV² of the synthetic tubes (0.083–0.115 green, 0.089–0.097 red) is above that
of TEF1 (0.059–0.066 and 0.055–0.075). Noise falls as expression rises across
the whole run, so the weaker promoters are expected to be noisier; read them
against the run-wide trend (Figure 7; Table 3).

## Quality checks

Spillover is −0.015% green into red and +0.195% red into green, so no
compensation was applied. Every group 3 tube is 6.7–77× above background.
Tube G3 pSyn1-GFP 1 followed the bright setup mixtures and picked up some of
their cells: 16 events in green and 13 in red, 0.10% of singlets. Too few to
move a median, they were removed before any CV was computed. G2's TEF1-RFP
strain is not fluorescent, so G2 has no red ratio.

## Replication

Each construct has two tubes, so the range between them is given instead of a
standard deviation.

## Data availability

Everything behind the figures above is published here under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): seven tidy tables
keyed on one sample identifier, the single-cell measurements, and the metadata
needed to read them without this page. `samples.csv` is the design of the
experiment, one row per tube; every other table carries `sample_id`, and
`ratios.csv` names two tubes per row because a promoter activity is a quotient
of two measurements.

`events.csv` holds 96,608 single cells, 2,000 drawn from each of the 50 tubes
under a fixed seed, with forward and side scatter and both fluorescence
channels. The gate travels as a flag rather than as a filter, so it can be
reproduced, replaced or learned. Each row keeps the index of its event in the
source `.fcs` file.

Two warnings for anyone modelling it. Cells are not independent observations:
every cell in a tube shares its promoter, its reporter and its culture, so a
split made over cells reports an accuracy that does not exist — split on
`sample_id` or on construct, and treat 31 construct tubes as the sample size.
Fluorescence is lognormal over four orders of magnitude, so transform before
anything that assumes symmetry.

The defects are in the data rather than removed from it: the empty SNQ2-mSc
tube, G2's non-fluorescent TEF1-RFP reference, the two G2 tubes named as
repeats of replicate 1, and the aborted ENO2-mSc run are all present and
flagged. `data_dictionary.csv` gives the type, unit and meaning of every
column; `croissant.json` says the same in the MLCommons Croissant format, which
machine-learning dataset loaders read directly.

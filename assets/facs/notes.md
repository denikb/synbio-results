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
brightest group's, and its RFP 2,390 a.u., 5% of the brightest. Its RFP is the
dimmest of the course; in green it is all but tied with G1 (2,950 a.u.), the two
of them 7–13× below G4 and G2. That is a result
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
of TEF1 (0.059–0.066 and 0.055–0.074). Noise falls as expression rises across
the whole run, so the weaker promoters are expected to be noisier; read them
against the run-wide trend (Figure 7; Table 3).

## Quality checks

Spillover is −0.015% green into red and +0.188% red into green, so no
compensation was applied. Every group 3 tube is 6.7–77× above background.
Tube G3 pSyn1-GFP 1 followed the bright setup mixtures and picked up some of
their cells: 16 events in green and 13 in red, 0.10% of singlets. Too few to
move a median, they were removed before any CV was computed. G2's TEF1-RFP
strain is not fluorescent, so G2 has no red ratio.

## Replication

Each construct has two tubes, so the range between them is given instead of a
standard deviation.

## Methods

**Acquisition.** All 50 tubes of the course were acquired on a BD FACSCanto
on 09 Dec 2026 in one session, at one set of detector voltages (FSC 80,
SSC 310, 488 nm B detector 400, 561 nm C detector 550). Green fluorescence
was read in 488-B-A (excitation 488 nm, emission band-pass 530/30 nm) and red
in 561-C-A (excitation 561 nm, band-pass 610/20 nm). The FCS files name the
lasers but not the filters; the filters are those of the facility's
FACSCanto configuration (3-laser, 8-color, 2B-4YG-2V) in its instrument
specification sheet. The group 3 tubes held 15,000–30,000
events each. The FCS 3.0 files were read directly by our own Python script;
no vendor software or FlowCal was used for the numbers on this page.

**Gating.** Each tube was gated on its own, in four steps (Figure 1):

1. *Boundary events.* Events at the top of the digitiser (262,143) in
   FSC-A, SSC-A or either fluorescence channel carry no real value and were
   removed, as were events with zero or negative scatter.
2. *Singlets.* Single cells have a near-constant FSC-H/FSC-A ratio, and
   budding pairs and clumps have a lower one. Events more than 3 robust SDs
   (1.4826 × median absolute deviation) from the tube's median ratio were
   removed.
3. *Scatter density gate.* The singlets were binned on log FSC-A against
   log SSC-A (128 × 128 bins, Gaussian smoothing of 2 bins), and the densest
   50% of them were kept, as in FlowCal's density gate. This keeps cell size
   roughly matched between a construct and its background control.
4. *Carryover guard.* In a strain's reporter channel, events more than
   5 robust SDs above the median (on an asinh scale) were removed. In the
   channel whose reporter it does not carry, events above 20,000 a.u. were
   removed, just below the dimmest cells of the setup mixtures, which are
   what carries over. This step removed the 29 carried-over events of tube
   G3 pSyn1-GFP 1 and at most 10 events from any other group 3 tube.

The gate kept 6,800–15,000 cells per group 3 tube (43–50% of events).
Tubes with fewer than 5,000 gated cells are reported but flagged as
unusable.

**Background and limit of quantification.** Autofluorescence was taken from
the non-fluorescent parental strain YDK901-1, gated the same way. We chose
it over BY4741 because its scatter matches the constructs. Using BY4741
instead changes P by +4.6% in green and +1.3% in red, less than the spread
between tubes. The limit of quantification is the 99th percentile of the
background; a tube whose median lies below it is flagged.

**Per-tube statistics.** For every tube, the reporter channel gives the
median, mean, variance, quartiles and 99th percentile of the gated cells.
The corrected median is the tube median minus the background median. We
report medians because single-cell fluorescence is skewed over several
orders of magnitude, and a median is not moved by the few events a gate
misses.

**Promoter activity.** For each group and colour,

$$P = \dfrac{F_\text{synthetic} - F_\text{background}}{F_\text{TEF1} - F_\text{background}}$$

with F the tube median. The two constructs differ only in the promoter, so
the division cancels everything that multiplies the signal: brightness,
maturation and folding of the reporter, detector gain and drift.
Autofluorescence adds to the signal rather than multiplying it, so it has to
be subtracted first. Each synthetic tube was paired with the TEF1 tube of the
same replicate number, and the two tube ratios were combined as a geometric
mean, with the lower and upper tube values as the range. A ratio is left
undefined when the TEF1 tube is below the limit of quantification, and a
synthetic tube below it is dropped.

**Expression noise.** Noise is the background-corrected squared coefficient
of variation,

$$\mathrm{CV}^2 = \dfrac{\sigma^2 - \sigma^2_\text{background}}{(\mu - \mu_\text{background})^2}$$

with σ² the variance and µ the mean of the tube. It is compared with the trend across all
samples of the run, because CV² falls as expression rises.

**Spillover.** Every strain carries one reporter, so each bright single-colour
tube of the run is its own spillover control: the rise in the other channel is
divided by the rise in the reporter channel, and the median over tubes is
taken. Spillover was −0.015% (green into red) and +0.188% (red into green),
so no compensation was applied.

**Figures.** Fluorescence axes use an asinh scale (cofactor 150), which is
linear near zero, where some dim-channel events are negative, and
logarithmic above it. In the box plots, boxes are the quartiles of the
single-cell distribution, whiskers the 10th–90th percentile, and points the
individual tubes.

**Software.** Python with numpy, pandas and scipy (`analyze_flow.py`). The
same run writes the figures, the tables and the dataset below, so every
number on this page comes from one pass over the raw files.

## Data availability

Everything behind the figures above is published here under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): seven tidy tables
keyed on one sample identifier, the single-cell measurements, and the metadata
needed to read them without this page. `samples.csv` is the design of the
experiment, one row per tube; every other table carries `sample_id`, and
`ratios.csv` names two tubes per row because a promoter activity is a quotient
of two measurements.

`events.csv` holds 96,608 single cells, up to 2,000 drawn from each of the 50
tubes under a fixed seed, with forward and side scatter and both fluorescence
channels. Two tubes held less than that and contribute everything they have:
the aborted ENO2-mSc run (482 cells) and the near-empty SNQ2-mSc tube (126).
The gate travels as a flag rather than as a filter, so it can be
reproduced, replaced or learned. Each row keeps the index of its event in the
source `.fcs` file.

Two warnings for anyone modelling it. Cells are not independent observations:
every cell in a tube shares its promoter, its reporter and its culture, so a
split made over cells reports an accuracy that does not exist — split on
`sample_id` or on construct, and treat 31 construct tubes as the sample size.
Fluorescence is lognormal over four orders of magnitude, so transform before
anything that assumes symmetry.

The defects are in the data rather than removed from it: the near-empty
SNQ2-mSc tube, G2's non-fluorescent TEF1-RFP reference, the two G2 tubes named as
repeats of replicate 1, and the aborted ENO2-mSc run are all present and
flagged. `data_dictionary.csv` gives the type, unit and meaning of every
column; `croissant.json` says the same in the MLCommons Croissant format, which
machine-learning dataset loaders read directly.

# Synthetic promoter activity in Saccharomyces cerevisiae measured by flow cytometry

Version 1.0.0 · 2026-12-11 ·
licence [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)

Flow cytometry of *Saccharomyces cerevisiae* carrying synthetic promoters that
drive green and red fluorescent reporters, with the promoter activities derived
from them. Measured in one session on a BD FACSCanto; all tubes share one set
of detector voltages, so the arbitrary units are comparable within a detector
across the whole dataset.

## Tables

| File | Rows | Columns | Contents |
|---|---|---|---|
| `samples.csv` | 50 | 24 | One row per tube: the design of the experiment, and the key every other table joins on. |
| `events.csv` | 96,608 | 9 | One row per cell. Scatter and fluorescence as measured, with the gate as a flag rather than a filter. |
| `sample_stats.csv` | 100 | 34 | One row per tube per detector: the summary statistics the report is built from. |
| `qc.csv` | 50 | 26 | One row per tube: acquisition and gating quality control, including the detector voltages. |
| `ratios.csv` | 15 | 16 | One row per test construct per replicate: promoter activity relative to TEF1. |
| `ratios_summary.csv` | 7 | 9 | One row per test construct: replicates combined. |
| `tube_numbers.csv` | 50 | 14 | Acquisition order, for looking a tube number up against a sample name. |

`data_dictionary.csv` gives the type, unit and meaning of every column of every
table. `croissant.json` is the same information in the MLCommons Croissant
format, which `mlcroissant` and similar loaders read directly.

## How the tables join

`samples.csv` is the design of the experiment and holds one row per tube.
Every other table carries `sample_id`, which is its key. `ratios.csv` names two
tubes per row, `test_sample_id` and `reference_sample_id`, because a promoter
activity is a quotient of two measurements.

## Using it for machine learning

`events.csv` is a feature matrix as it stands: five measured channels per cell,
plus the identifier of the tube the cell came from. Join it to `samples.csv` to
attach labels - promoter, reporter class, group.

Three things will cost you if you ignore them.

1. **Cells are not independent samples.** Every cell in a tube shares its
   promoter, its reporter, its culture and its moment on the instrument. A
   random split over cells puts cells from the same tube on both sides of it
   and will report an accuracy that does not exist. Split on `sample_id`, or
   better on construct, and treat the per-tube counts as a single observation.
2. **The design is small.** 31 construct tubes across four groups,
   15 of them carrying a synthetic promoter. Anything with many parameters
   will fit the tubes rather than the biology.
3. **Fluorescence is lognormal and spans four orders of magnitude.** Take logs
   before anything that assumes a symmetric distribution. Background-subtracted
   values in `sample_stats.csv` can be negative where a sample is at
   background, so a log transform there needs `asinh` or a floor.

`in_gate` is a flag, not a filter: `events.csv` holds up to 2,000 events
per tube, drawn uniformly from the raw file, gated and ungated alike, so that the
published gate can be reproduced, replaced or learned. Two tubes hold fewer events than that and contribute every event they have: `eno2_msc_aborted_run` (482) and `snq2_msc` (126).

## Known defects, recorded rather than removed

These are in the data because leaving them out would misrepresent it.

- One control strain tube, `SNQ2-mSc`, was acquired from what appears to be an
  empty tube: 126 events at 5.5 events per second against 130 to 470 elsewhere,
  and almost no side scatter. It is in the dataset with `usable = False`.
- `G2 pTEF-RFP`, a reference construct, is not fluorescent above background.
  Promoter activities for that group's red constructs are therefore undefined
  and are marked `usable_ratio = False`, not silently dropped.
- Two G2 tubes are named as though they repeat replicate 1 but were used as
  replicate 2; `note` says so and `suspect` flags them.
- One `ENO2-mSc` acquisition was aborted and repeated. Both files are present
  and the aborted one is labelled.
- Carryover between consecutive tubes was detected and guarded against; the
  events removed per tube are in `qc.csv`.

## Provenance

Every row of `events.csv` carries `event_index`, its position in the `.fcs`
file named in `samples.csv`, so any value can be traced to the raw
measurement. The raw `.fcs` files are not in this bundle; they are the primary
record and should be deposited alongside it.

Produced by `analyze_flow.py` and `fair_export.py`. Re-running them on the same
`.fcs` files reproduces this bundle byte for byte, the event subsample being
seeded (20261211).

## Citing

Kücükbayrak, Büsra Deniz & Fokken, Yaro (2026). Synthetic promoter activity in Saccharomyces cerevisiae measured by flow cytometry, version 1.0.0.

See `CITATION.cff`. The dataset has no DOI until it is deposited in a
repository; depositing it in one is what makes the identifier persistent.

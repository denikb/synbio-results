## Overview

Quantitative fluorescence microscopy of our p1f2 reporter strains: the synthetic
promoter and the TEF1 reference, each driving mNeonGreen (green) and mScarlet-I
(red), two clones each. Cells are segmented, and total cellular and nuclear
fluorescence are measured separately. All confidence intervals are 95% bootstrap
intervals, with cells resampled within each clone. The raw images and the
segmentation they feed are shown in Figures 1–2. The measurements that follow
come from the group 3 analysis (95 fields, 15,895 cells passing the filters),
and, wherever the groups are compared, from the whole-plate analysis of all four
groups (185 fields, 38,181 cells). Validation on held-out fields passed in both.

## Promoter strength

Our synthetic promoter reaches **0.20× TEF1** in green (95% CI 0.19–0.21; 0.23×
after TagBFP normalisation) and **0.34× TEF1** in red (0.29–0.41). All 16
clone-versus-clone ratios lie between 0.18 and 0.43. The BFP-normalised red
ratio is not pooled, because the two synthetic_red clones disagree and clone 1
has only 24 cells (Figure 3; Tables 1–2).

## Nuclear localisation

All eight clones have a median nuclear fraction within or above the nuclear
reference strains: 0.44–0.51 in green and 0.49–0.53 in red, against nuclear
references at 0.40–0.52 and 0.48–0.55 and cytoplasmic or membrane references at
0.30–0.35. The NLS therefore works in both reporters. The nucleus is detected in
the measured channel itself, which biases every fraction upward, so they are
read against the references rather than as absolute values (Figure 4; Table 3).

## Expression noise

CV² of the synthetic clones (0.15–0.21, excluding synthetic_red #1 with 24
cells) is similar to or slightly above TEF1 (0.12–0.18). Noise falls as
expression rises, so part of that difference follows from the lower expression
level alone: the dashed trend line is the comparison to make, not the clones
against each other (Figure 5; Table 4).

## Comparison between groups

To compare our constructs with the other groups', the same pipeline was run on
the whole plate: groups G1–G4, 32 clones, 185 fields and 38,181 cells passing
the filters. The whole-plate run gives the same group 3 values as the sections
above.

**Every synthetic promoter is weaker than TEF1.** Four of the eight
group-and-colour ratios can be pooled: 0.048× in green for G4, 0.142× in red for
G1, and our 0.20× (green) and 0.34× (red), each below 1 with its whole CI. Where
a clone does not express, the clone-by-clone range is given instead:
0.063–0.068× for G1 green, 0.048–0.051× for G2 green and 0.062–0.12× for G4 red.
Group 3 is the only group with a pooled ratio in both colours, and it has the
highest ratio in each, as in flow cytometry. Where both methods give a ratio they
agree: G1 red is 0.142 here and 0.131 by flow cytometry, and G4 green is 0.048 by
both (Figure 6; Tables 5–6).

**Five of 32 clones are dark.** G1 and G2 synthetic_green #2 and both G2 TEF_red
clones carry TagBFP but show no reporter signal. G4 synthetic_red #1 has only 9
cells, with TagBFP at background too, so it probably contains few or no real
cells. These clones are why the other groups lack pooled ratios; all eight group
3 clones express. Flow cytometry also dropped one G1 pSyn1-GFP tube as below its
limit of quantification and found G2's TEF1-RFP strain not fluorescent
(Figure 6; Table 6).

**Same promoter, different reporters.** Every group used the same TEF1 promoter
but designed its own reporters. TEF1 brightness spans 8-fold in green (G2 9,928
counts, G4 6,423, G1 1,329, G3 1,253) and 15-fold in red (G4 9,086, G1 3,009,
G3 598), so these differences come from the reporters. The ranking is the same as
in flow cytometry, with G1 and G3 nearly equal in green. Dividing by the group's
own TEF1 construct cancels the reporter, which is why the ratios, not the raw
counts, are compared between groups (Figure 6; Table 6).

## Localisation and noise across groups

**Nuclear localisation.** All eight group 3 clones lie within or above the
nuclear references. G1's clones are nuclear in green; in red they sit just below
the red nuclear references but far above the non-nuclear ones. All of G4's
clones and G2's two TEF1-green clones sit with the cytoplasmic and membrane
references, although the sample sheet lists every construct as nuclear. G2's
synthetic green clone is nuclear, so in G2 only the bright TEF1-green construct
is affected (Figure 7).

**Noise.** Group 3's clones have the highest raw CV² of the plate (0.12–0.21;
all other groups 0.04–0.14), also compared with G1's clones at a similar
expression level. This excludes G3 synthetic_red #1 and G4 TEF_red #2, which
have only 24 and 23 cells. After TagBFP normalisation, group 3's CV² (0.08–0.14)
falls within the range of G1 and G2 (0.07–0.17), so most of the extra noise is
shared with the TagBFP control and is not specific to our promoters (Figure 8).

## Quality checks

Channel bleed-through is below 0.3% everywhere, and the two background strains
agree. In the intensity ladder, ENO2 comes out dimmer than CDC19 in both
channels, which is not the expected order of the reference strains.

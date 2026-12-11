# Project 1 — group 3: annotated constructs and parts

Annotation of the six synthesised fragments and the four expression
constructs they assemble into, derived from the submitted sequences
(`Sequences Project 1 Round 1 Group 3.tsv`). Every boundary below was
located in the sequence itself rather than copied from the design
document, and every file is re-parsed and checked after it is written
(458 checks, all passing).

## Files

| Folder | Contents |
|---|---|
| `constructs/` | the four assembled expression constructs, 1 file each |
| `parts/` | each separate part: homology arms, promoters, CDSs, NLS tag, terminator |
| `fragments/` | the six fragments exactly as ordered for synthesis |
| `part_table.tsv` | length and GC of everything |
| `qc_report.txt` | the full QC scan and its findings |

## How a construct is built

```
  p1f2.a (promoter fragment)                 p1f2.b (reporter fragment)
  |------------------------------------|    |----------------------------------|
  [ OL-1 ][    promoter    ][ ATG + 14 codons ][ ...FP...NLS ][Tsynth50][ OL-2 ]
   80 bp                              45 bp overlap                50 bp     60 bp
```

The 45 bp overlap between the two fragments **is the first 45 bp of the
reporter ORF** — the promoter fragment runs past its own ATG by 14 codons,
so the start codon is present on both fragments. OL-1 and OL-2 are the
fixed homology arms (to fragment p1f1 and to the downstream target); they
are supplied by the course and are not part of the group design.

## The four constructs

| # | File | Promoter | Reporter | Role | Length |
|---|---|---|---|---|---|
| 1 | `constructs/1_pSyn1-ymUkG1.gb` | SynTEF-GPD v2 | ymUkG1 | test, green | 1222 bp |
| 2 | `constructs/2_pTEF1-ymUkG1.gb` | pTEF1 | ymUkG1 | reference, green | 1519 bp |
| 3 | `constructs/3_pSyn2-ymScarlet.gb` | SynUASrpg | ymScarlet | test, red | 1237 bp |
| 4 | `constructs/4_pTEF1-ymScarlet.gb` | pTEF1 | ymScarlet | reference, red | 1534 bp |

Cassette lengths without the fixed arms: pSyn1-ymUkG1 1082 bp, pTEF1-ymUkG1 1379 bp, pSyn2-ymScarlet 1097 bp, pTEF1-ymScarlet 1394 bp.

## Part lengths

| Part | Length | GC | What it is |
|---|---|---|---|
| OL-1 | 80 bp | 28.8% | homology arm / overlap to fragment p1f1; identical in all four promoter fragments |
| OL-G | 45 bp | 37.8% | overlap between the green promoter fragment and the green reporter fragment |
| OL-R | 45 bp | 33.3% | overlap between the red promoter fragment and the red reporter fragment |
| OL-2 | 60 bp | 16.7% | downstream homology arm / overlap; identical in both reporter fragments |
| SynTEF-GPD v2 | 282 bp | 20.6% | synthetic promoter, hybrid UAS-TEF + UAS-GPD (285 bp counted through the ATG) |
| SynUASrpg | 282 bp | 29.4% | synthetic promoter, 149 bp TEF2-derived UASrpg (285 bp counted through the ATG) |
| pTEF1 | 579 bp | 35.1% | native TEF1 promoter, upstream stop codon to start codon (582 bp through the ATG) |
| ymUkG1 | 681 bp | 40.1% | green FP coding sequence, 227 aa, no stop codon |
| ymScarlet | 696 bp | 37.5% | red FP coding sequence, 232 aa, no stop codon |
| 2xSV40NLS | 66 bp | 45.5% | GGSG-PKKKRKV-GGSG-PKKKRKV, replaces each FP's own stop codon |
| ymUkG1-2xSV40NLS | 750 bp | 40.4% | the complete green ORF including its stop codon |
| ymScarlet-2xSV40NLS | 765 bp | 38.2% | the complete red ORF including its stop codon |
| Tsynth50 | 50 bp | 8.0% | designed synthetic terminator, the same one in both cassettes |

## Significant features

### Promoters

Coordinates are relative to the first base of the promoter (OL-1 removed).

**SynTEF-GPD v2** — 282 bp

| Element | Position | Length | Sequence / note |
|---|---|---|---|
| poly(dA:dT) tract | 1–24 | 24 nt | `TTAAATTTTTATATTTTTTAAAAA` |
| UAS-TEF (Rap1 site) | 25–51 | 27 nt | `CTTCAAAACACCCAAGCACAGCATACT` |
| inter-UAS spacer | 52–58 | 7 nt | `TTAAATT` |
| UAS-GPD | 59–98 | 40 nt | `GTAGGTGTCTGGGTGAACAGTTTATTCCTGGCATCCACTA` |
| UAS-TATA A/T-rich spacer | 99–211 | 113 nt | `TTAAATTTTCTTATTTAAAC…CTATTTAGATTCCG` |
| TATA box | 212–218 | 7 nt | `TATAAAA` |
| PIC region | 219–238 | 20 nt | `TCTTTATTTCTTTATTTTCT` |
| scanning region | 239–248 | 10 nt | `TTATTTTATT` |
| predicted TSS region | 249–266 | 18 nt | `AAAAAAGTAAGCAAAAAA` |
| predicted 5' UTR (leader) | 249–282 | 34 nt | `AAAAAAGTAAGCAAAAAAAAACAAACAAAAAAAA` |
| Kozak context (-5..-1) | 278–282 | 5 nt | `AAAAA` |

**SynUASrpg** — 282 bp

| Element | Position | Length | Sequence / note |
|---|---|---|---|
| poly(dA:dT) tract | 1–24 | 24 nt | `TTAAATTTTTATATTTTTTAAAAA` |
| UASrpg (TEF2-derived) | 25–173 | 149 nt | `AAGGTATCTATAGACCGCCA…TTTTAGGCTCACCA` |
| Rap1 core (RMACCCANNCAYY) | 75–87 | 13 nt | `GCACCCACACATT` |
| inter-UAS linker | 174–180 | 7 nt | `TTAAATT` |
| UAS-TATA A/T-rich spacer | 174–211 | 38 nt | `TTAAATTTTCTTATTTAAACTTTAAAGTATTTCTCAGA` |
| TATA box | 212–218 | 7 nt | `TATAAAA` |
| PIC region | 219–238 | 20 nt | `TCTTTATTTCTTTATTTTCT` |
| scanning region | 239–248 | 10 nt | `TTATTTTATT` |
| predicted TSS region | 249–266 | 18 nt | `AAAAAAGTAAGCAAAAAA` |
| predicted 5' UTR (leader) | 249–282 | 34 nt | `AAAAAAGTAAGCAAAAAAAAAAAAACAAAAAAAA` |
| Kozak context (-5..-1) | 278–282 | 5 nt | `AAAAA` |

**pTEF1** — 579 bp native promoter

| Element | Position | Length | Sequence / note |
|---|---|---|---|
| UAS-TEF (Rap1 site) | 239–265 | 27 nt | `CTTCAAAACACCCAAGCACAGCATACT` |
| Kozak context (-5..-1) | 575–579 | 5 nt | `ACAAA` |

Geometry checks against the handout rules:

| Rule | SynTEF-GPD v2 | SynUASrpg |
|---|---|---|
| TATA box = TATAAAA | yes | yes |
| TATA → TSS, 29–69 bp | 37 bp | 37 bp |
| UAS midpoint → TATA, ~150 bp | 150.0 bp | 112.5 bp |
| 5′ UTR short, A-rich, no uAUG | 34 nt, 82% A, none | 34 nt, 85% A, none |
| Kozak −5..−1, A at −3 | AAAAA | AAAAA |
| poly(dA:dT) nucleosome-disfavouring tract | 24 nt | 24 nt |

The two synthetic promoters are identical from the TATA box onward except
at **one base** (promoter position 270: C in SynTEF-GPD v2, A in
SynUASrpg), a GC-seeding change from the v2 redesign.

### Coding sequences

| | ymUkG1 | ymScarlet |
|---|---|---|
| FP coding sequence | 681 bp (227 aa) | 696 bp (232 aa) |
| NLS tag | 66 bp (22 aa) | 66 bp (22 aa) |
| stop codon | TAA | TGA |
| complete ORF | 750 bp | 765 bp |
| GC | 40.4% | 38.2% |
| chromophore-forming tripeptide | QYG, aa 63–65 | MYG, aa 67–69 |
| internal in-frame stops | none | none |

`ymScarlet` matches the published mScarlet protein sequence exactly over
all 232 residues, and residue 74 is Thr, so it is mScarlet and not
mScarlet-I (which carries T74I).

### NLS tag

| Element | Position in the tag | Length |
|---|---|---|
| GGSG linker | 1–12 | 12 bp |
| SV40 NLS (PKKKRKV) | 13–33 | 21 bp |
| GGSG linker | 34–45 | 12 bp |
| SV40 NLS (PKKKRKV) | 46–66 | 21 bp |

### Terminator — Tsynth50

| Element | Position | Length | Sequence |
|---|---|---|---|
| efficiency element (TA)13 | 1–26 | 26 nt | `TATATATATATATATATATATATATA` |
| linker | 27–32 | 6 nt | `AATACG` |
| AATAAA positioning element | 33–38 | 6 nt | `AATAAA` |
| misc_feature | 39–45 | 7 nt | `TTTCAAA` |
| misc_feature | 46–50 | 5 nt | `TTTCT` |

## QC findings

Everything required for the constructs to work checks out: clean 45 bp
joins, each overlap present exactly once, both ORFs in frame with no
internal stop, both leaders 34 nt and free of upstream AUGs, TATAAAA
37 bp upstream of the predicted TSS in both synthetic promoters, and no
AATAAA, ATTAAA or T₅ tract inside either ORF. The green and red overlaps
share only 5 bp, so no fragment can recombine with the wrong partner.

The ORFs were adjusted for synthesis compatibility after the codon
optimiser ran, so the design notes have been brought in line with the
fragments as ordered. What the sequences show — `qc_report.txt` has the
detail:

1. **Both ORFs clear the constraints that matter for synthesis**: no
   Type IIS site (BsaI, BsmBI, SapI, BbsI), and no G or C run longer
   than three.
2. **One homopolymer stands out.** ymScarlet has no run longer than
   four; ymUkG1 has exactly one, AAAAAAA at ORF position 401 — the one
   place synthesis and Sanger reads are likely to slip, and worth
   recoding.
3. **Common restriction sites are present in both ORFs**: HindIII at 671
   in ymUkG1; EcoRI at 31, XbaI at 208 and HindIII at 434 in ymScarlet.
   Harmless for an assembly joined by homologous recombination, but the
   ORFs are not drop-in parts for a restriction-cloning workflow.
4. **ymScarlet is 37.5% GC**, not the 38.8% carried over from the
   pre-synthesis draft; ymUkG1’s 39.9% still holds.
5. **The tandem NLS is a 33 bp exact direct repeat** — both GGSG-PKKKRKV
   units use identical codons. It is the longest direct repeat in every
   construct. Recoding the second copy synonymously would remove it.
6. SynUASrpg places its UAS midpoint 112.5 bp upstream of the TATA box,
   not the ~150 bp rule that SynTEF-GPD v2 meets exactly — a consequence
   of the 149 bp UASrpg block with the spacer trimmed to 38 bp.


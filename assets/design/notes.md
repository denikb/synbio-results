## Overview

Our Project 1 design: one synthetic promoter, one synthetic terminator, and two
nuclear-localised fluorescent reporters. The promoter and the terminator are
built from characterised modules rather than lifted from existing yeast
sequence — reusing a strong natural promoter or terminator is not allowed, and
designs are also ranked on how little homology they share with the genome. The
same terminator, NLS and linker are used in both cassettes, so a
green-versus-red difference points to the ORFs rather than to the surrounding
parts.

## The synthetic promoter

The promoter is 285 bp including the ATG. Activation comes from the intact
149 bp UAS_rpg of TEF2, the R1·R2·R3 Rap1 cluster, upstream of a TATAAAA core,
a T/C/A-rich PIC region, a 10 bp scanning segment and a 34 nt A-rich 5′ UTR
with no upstream ATGs.

It is promoter 1 with two blocks changed, everything else untouched, so that a
measured difference between the two can be traced to those changes rather than
to the core promoter or the leader. **Change 1, the activation module:** the
27 bp UAS_TEF with its single Rap1 site and the 40 bp UAS_GPD are replaced by
the one 149 bp native UAS_rpg, whose three Rap1 sites keep their genomic
spacing. Rap1 is one of the strongest activators in yeast and actively pushes
nucleosomes off DNA. A silent CTG substitution in the flank removes a stray ATG
that would otherwise have acted as a false start codon in the leader.
**Change 2, the spacer:** UAS_rpg is 109 bp longer than the module it replaces,
so the A/T-rich spacer was trimmed from 113 bp to its first 38 bp, in a
GC-corrected version, keeping the promoter inside the 400 bp limit (Figure 1).

## The synthetic terminator

Tsynth50 is 50 bp: a (TA)₁₃ efficiency element, a 6 bp AT-rich linker, the
AATAAA positioning element, a TTTCAAA poly(A) site directly against it, and a
downstream T-tract. It carries no ATG, none of the ten most common restriction
sites and no unintended homopolymer runs, and its longest genomic match, 29 bp,
lies entirely inside the intentional TA tract. Neither ORF contains an internal
AATAAA, ATTAAA or T₅ tract, so neither transcript terminates early (Figure 2).

## The fluorescent proteins

**ymUkG1** (green, 684 bp) and **ymScarlet** (red, 699 bp), both monomeric and
both codon-optimised for yeast. Codon optimisation was treated as the single
largest lever on expression rather than as a finishing touch: optimising a GFP
for *S. cerevisiae* can change its fluorescence in yeast by up to 100-fold.
ymUkG1 was taken from the published sequence and recalculated here at CAI 0.877
and 39.9% GC. For ymScarlet no public DNA sequence exists, so the reference
protein was optimised from scratch to CAI 0.929 and 38.8% GC, free of internal
stop codons, of the ten most common restriction sites and of homopolymer runs
of four or more bases — unlike the published Addgene ymScarlet, which carries
internal EcoRI, XbaI and HindIII sites (Figure 3).

## The nuclear localisation signal

Both reporters carry a tandem SV40 large-T NLS fused to the C-terminus of the
fluorescent protein: FP-GGSG-PKKKRKV-GGSG-PKKKRKV, 66 bp in all, replacing the
ORF's own stop codon. C-terminal placement is the configuration reported to
work for fluorescent-protein fusions, and the flexible Gly-Gly-Ser-Gly linker
matters as much as the signal itself - terminal accessibility is what importin
has to reach, and the spacer keeps the tag from crowding the chromophore. Two
copies rather than one is deliberate: a GFP-sized monomer is small enough to
cross the nuclear pore by passive diffusion, so a single NLS can leave
detectable cytoplasmic fluorescence, while a tandem signal typically gives a
higher nuclear-to-cytoplasmic ratio. The same NLS and linker sit in both
cassettes, so a green-versus-red difference in localisation reports on the
protein rather than on the tag (Figure 4).

## The two constructs

Each cassette is a single transcription unit: promoter, the ORF, a tandem SV40
NLS fused to the C-terminus of the fluorescent protein in place of its own stop
codon, and Tsynth50. The designed region is 1,082 bp for the green construct
and 1,097 bp for the red, both inside the 1.2 kb limit for p1f2. The fixed
C-SWAT homology arms on either side are copied unchanged and are not part of
the design (Figure 4).

## Trade-offs

- Trimming the spacer puts the UAS midpoint about 113 bp from the TATA box
  rather than 150 bp, though the cluster now spans roughly 38–187 bp upstream.
- The 149 bp native UAS_rpg fragment carries more genomic homology than
  promoter 1 does, which costs novelty score in exchange for stronger expected
  activation.
- The terminator's 6 bp linker is shorter than the 10–20 bp recommended, a
  deliberate trade inside the 50 bp budget, spent on the efficiency element
  instead because its length carries the larger effect.
- Because (TA)₁₃ is a 26 bp tandem repeat shared by both cassettes, the
  assembled loci are worth confirming by colony PCR.
- The matched comparison set in the assembly notes also lists an NLS-free
  passive-distribution control and a bipartite comparator, neither of which
  was built, so the tandem choice is reasoned rather than measured.
- ymUkG1 is less widely used than EGFP, so there are fewer published yeast
  protocols to fall back on.

## The brief

The course gives each group two reporter proteins, a green and a red one, and
asks for **two promoters per reporter**: one we design ourselves and the yeast
TEF1 promoter as a reference. That makes four expression constructs, built from
six synthesised DNA fragments — four promoter fragments and two reporter
fragments (Figure 1).

Each construct goes into a strain of its own, so test and reference differ in
the promoter fragment alone: reporter sequence, NLS, terminator and integration
site are identical. The two TEF1 fragments carry the same promoter sequence
twice and differ only in their overlap region — the first 45 bp of the green or
the red ORF — so that each one recombines with the right reporter. No vector is
involved: the fragments are co-transformed and recombine through that overlap
directly at the target site in the genome, with OL-1 and OL-2 as the homology
arms to that site.

What is ours to decide: the two synthetic promoters, the two reporter variants
and their codon optimisation, the NLS and where it sits, and the terminator.
The reporter ORFs are not taken over as ready-made DNA but reverse-translated
from the amino-acid sequence with a codon-usage table we computed ourselves —
that is what the [Codon Optimiser](/software) was written for.

Because every group builds the same two TEF1 constructs, the quantity we
compare is **each construct divided by our own TEF1 construct carrying the same
reporter**. That ratio cancels what the reporter protein contributes —
brightness, maturation, codon usage, detector gain — and is what makes a
promoter from one group comparable with a promoter from another. We fixed it
before the first measurement; the arithmetic behind it is on the
[flow cytometry](/facs) page.

## What makes a yeast promoter strong

A yeast promoter is a stack of parts, and each one has a rule attached
(Figure 2). Upstream activating sequences carry the activator sites; a
nucleosome-free region, held open by poly(dA:dT) tracts, keeps the whole thing
accessible; an A/T-rich spacer sets the distance to the core promoter, whose
TATA box, pre-initiation-complex region and scanning segment decide where
transcription starts; and the leader decides how well the transcript is
translated. The rules we designed against are quantitative ones (Figure 3):
TATAAAA rather than a degenerate box, the UAS cluster about 150 bp upstream of
it, 29–69 bp from TATA to the transcription start site, an A/T- or T/C-rich
PIC region rather than a G/C-rich one, a short scanning segment, and a short,
A-rich, unstructured leader with an A at −3 and no upstream ATG.

Rather than take a strong natural promoter — which the project does not allow —
we built our activation modules from characterised pieces of native ones. To
find them we scanned eight native yeast promoters for transcription-factor
sites (Figure 4, Table 2). pTEF1, the reference we build anyway, is the first
row: its two documented Rap1 sites are exactly the elements our synthetic UAS
modules borrow.

## The two promoters we designed

Both promoters are 285 bp including the start codon and share an identical
24 nt poly(dA:dT) tract, TATA box, PIC region, scanning segment and
transcription start site, so **almost every difference between them is a
difference in UAS architecture** (Figure 5). The one exception is a single base
in the 34 nt leader — a C in pSyn1 where pSyn2 has an A — which is one of the
GC-seeding changes version 2 needed to pass the synthesis check.

**pSyn1 — SynTEF–GPD v2** (green) uses a hybrid, two-element UAS: the 27 nt
Rap1-containing UAS of TEF1 and the 40 nt UAS of GPD/TDH3, joined by a 7 nt
linker, with the UAS mid-point 150.0 bp upstream of the TATA box. Two different
activator modules rather than two copies of one, so the promoter carries no
repeat that could recombine.

**pSyn2 — SynUASrpg** (red) replaces both of them with the single 149 nt
TEF2-derived UASrpg, which keeps its Rap1 cores at their native spacing. Rap1
is one of the strongest activators in yeast and actively pushes nucleosomes off
DNA, so an intact cluster should recruit more of it than two isolated sites
lifted out of their context. It is 75 nt longer than the two-module UAS it
replaces, so the region between UAS and TATA was cut from 113 nt to 38 nt — a
7 nt linker and a 31 nt spacer — to keep the promoter at 285 bp. Both promoters
therefore run exactly 187 nt from the start of the UAS to the TATA box; what
changes is how much of that is UAS. The trade shortens the UAS-to-TATA distance
to 112.5 bp, and that is the one design rule we knowingly broke (Table 1).

Length is itself part of the design: 285 bp against 582 bp for pTEF1, less than
half the native promoter for two activator modules instead of two Rap1 sites
spread over 580 bp (Figure 6). What the two of them actually drove is on the
[flow cytometry](/facs) and [microscopy](/microscopy) pages.

The A/T-rich spacer that keeps nucleosomes away is also what makes the sequence
hard to synthesise. Version 1 of SynTEF–GPD fell to 4% GC in its weakest 50 bp
window and was rejected at the synthesis check; version 2 leaves every
functional element untouched and seeds G and C into the spacer alone, lifting
the floor to 12% (Figure 7).

## The terminator

The terminator is free in this project, and worth designing rather than
reusing: terminator choice changes transcript abundance several-fold and
protein output more, mostly through mRNA half-life. Tsynth50 puts the three
things yeast 3′-end formation needs into 50 bp, in order: a (TA)₁₃ efficiency
element, a 6 nt linker, the AATAAA positioning element, a TTTCAAA poly(A) site
directly against it, and a short T-tract (Figure 8).

Most of the budget went to the efficiency element, because its length is the
strongest single lever on terminator strength and a TA tract also keeps
nucleosomes off the 3′ end; the linker is correspondingly shorter than the
10–20 nt usually recommended. The sequence carries no ATG, none of the ten most
common restriction sites and no unintended homopolymer run, and neither reporter
ORF contains an internal AATAAA, ATTAAA or T₅ tract, so neither transcript
terminates early. The same terminator sits in both cassettes.

## The reporters

Both reporters were chosen on brightness **measured inside yeast**, not on
extinction coefficient times quantum yield, which predicts cellular brightness
poorly — codon usage dominates instead, and optimising a GFP for *S.
cerevisiae* can change its fluorescence in yeast by up to 100-fold.

**ymUkG1** (green, 684 bp) is the brightest GFP measured in yeast by flow
cytometry, roughly 40% above yEGFP. **ymScarlet** (red, 699 bp) is the
brightest genuinely monomeric red protein in direct yeast comparison. Both are
monomeric, which matters because each is fused through the same linker to the
same nuclear tag. Their emission maxima are 95 nm apart and each sits beside
one of the cytometer's two laser lines, so the green and the red construct are
read in separate detector channels (Figure 9).

Both ORFs were reverse-translated from the protein sequence with our own codon
optimiser and then adjusted for synthesis compatibility, so what follows
describes the fragments as ordered rather than the optimiser's first output:
ymUkG1 at CAI 0.877 and 39.9% GC, ymScarlet at CAI 0.929 and 37.5% GC, both
free of internal stop codons and of Type IIS sites — no BsaI, BsmBI, SapI or
BbsI in either — and with no G or C run longer than three anywhere.

Two things the adjustment left behind. ymUkG1 carries a 7-base A tract at ORF
position 401, the only homopolymer run longer than four in either ORF and the
place where synthesis and Sanger reads are most likely to slip; recoding that
one stretch would cost nothing. And both ORFs carry common restriction sites —
HindIII at 671 in ymUkG1, EcoRI at 31, XbaI at 208 and HindIII at 434 in
ymScarlet. Neither matters for this assembly, which joins fragments by
homologous recombination rather than by cutting and ligating, but it does mean
the ORFs are not drop-in parts for a restriction-cloning workflow.

## The nuclear localisation signal

Both reporters carry a tandem SV40 large-T NLS fused to the **C-terminus** of
the fluorescent protein, in place of the ORF's own stop codon:
FP–GGSG–PKKKRKV–GGSG–PKKKRKV, 66 bp in all (Figure 10).

Three decisions sit in that line. C-terminal placement, because that is the
configuration reported to work for fluorescent-protein fusions. A flexible
Gly-Gly-Ser-Gly linker, because terminal accessibility is what importin has to
reach and the spacer keeps the tag from crowding the chromophore — the linker
matters about as much as the signal. And two copies rather than one, because a
GFP-sized monomer is small enough to cross the nuclear pore by passive
diffusion, so a single NLS can leave detectable cytoplasmic fluorescence while
a tandem signal gives a higher nuclear-to-cytoplasmic ratio.

The same tag and the same linker sit in both cassettes, so a green-versus-red
difference in localisation would report on the protein rather than on the tag.
Whether it put the reporters in the nucleus is a question for the
[microscopy](/microscopy) page.

## The full construct

Each cassette is a single transcription unit: promoter, the reporter ORF, the
tandem NLS in place of its stop codon, and Tsynth50 — 1,082 bp designed for the
green construct and 1,097 bp for the red, both inside the 1.2 kb limit for p1f2
(Figure 11). The fixed homology arms on either side are copied unchanged and
are not part of the design.

**Each synthetic promoter was built with one reporter only:**

- **pSyn1 — SynTEF–GPD v2 → ymUkG1**, the green reporter, against a reference
  strain carrying **pTEF1 → ymUkG1**.
- **pSyn2 — SynUASrpg → ymScarlet**, the red reporter, against a reference
  strain carrying **pTEF1 → ymScarlet**.

That pairing is fixed for the whole project, and it is why each promoter is
only ever read against the pTEF1 construct carrying *the same* reporter
(Figure 11b). pSyn1 against pSyn2 is not a promoter comparison: the two differ
in reporter as well, and the reporters differ in brightness, maturation and
codon usage. Within a colour, promoter is the only thing that changes.

Read left to right, the cassette is the assembly plan as much as the product.
The 45 bp overlap through which the two fragments recombine lies **inside the
coding sequence**: the promoter fragment runs past its own ATG and carries the
first 45 bp of the reporter ORF, which the reporter fragment then begins with.
That is why the two pTEF1 fragments are not interchangeable — they hold the
same 582 bp of promoter and differ only in which reporter's first 45 bp they
end on. OL-1 and OL-2 carry the finished unit into the genome at one defined
site, and swapping the one marked block — promoter for pTEF1 — is the whole
difference between a test strain and its reference.

## How much of it is yeast genome

Designs are also ranked on how little homology they share with the genome, so
we measured it rather than asserted it, in two ways: an exact-match scan of
every position of each designed sequence against both strands of the S288C
reference genome (RefSeq R64, 12.16 Mb), and a BLAST alignment of the same
sequences against the 17 chromosome records, which allows mismatches
(Figure 12, Tables 3 and 4).

Both the designs and yeast intergenic DNA are AT-rich, and against 12 Mb an
exact match of 14–17 bp happens by chance everywhere — the measured background
here is 14–16 bp, so **anything up to about 20 bp is noise, not homology**.

Above that band, every match falls where we put it. In pSyn1 the longest is the
40 bp UAS_GPD module at 100% identity (E = 2 × 10⁻¹⁴), which occurs once in the
genome, in the TDH3/GPD promoter on chromosome VII; the UAS_TEF module gives
28 bp at 100% in the TEF1 promoter on chromosome XVI. Those two are the *only*
hits in the whole promoter with E < 10⁻⁵, and together they leave 24% of it
inside an exact match of 25 bp or more. pSyn2 is the opposite trade: its UASrpg
block aligns over 149 bp at 99.3% identity to the TEF2 promoter on chromosome
II (E = 10⁻⁷⁵), covering more than half the promoter. A single substitution is
the only reason the longest *exact* match reads 103 bp — which is a good
illustration of why we ran both methods.

Outside those modules both promoters are clean: the longest exact match
anywhere else is 20 bp in pSyn1 and 23 bp in pSyn2, both in the poly-A leader,
which is low-complexity sequence rather than shared ancestry. The spacer, the
TATA box, the PIC region and the scanning segment contribute nothing above
background.

Tsynth50 behaves differently again. Its longest exact match is 30 bp — the
(TA)₁₃ tract plus four bases of run-on, at two loci on chromosome IV — and with
mismatches allowed the best alignment runs 41 bp at 92.7%, still anchored on
that tract. But it is spread over hundreds of AT-rich loci rather than pointing
at one place, which is the signature of generic low-complexity DNA and not of a
copied terminator. The functional half, the last 24 bp that actually ends the
transcript, reaches only 17 bp of exact match and is genome-novel.

**One methodological warning**, because it would have changed our answer: the
obvious run — megablast against NCBI's `nt`, restricted to *S. cerevisiae* —
returns "no significant similarity found" for all three sequences. That is an
artifact. `nt` is now core_nt, which excludes most eukaryotic chromosome
records; the restricted database searched was 9.0 Mb of mostly mRNA sequence,
and promoter and terminator DNA is intergenic, so it is invisible there.
Reported as-is it would have claimed no homology for a sequence that contains a
100%-identical native UAS. The numbers above come from searching the
chromosome records themselves.

## Trade-offs

- Trimming the spacer in pSyn2 puts the UAS mid-point 112.5 bp from the TATA
  box rather than 150 bp. The cluster is larger and better spaced internally;
  the distance rule was traded for it.
- pSyn2's 149 bp native block carries far more genomic homology than pSyn1
  does, which costs novelty score in exchange for stronger expected activation.
  The two promoters also drive different reporters, so comparing them against
  each other is not a clean promoter comparison in any case — each one against
  its own pTEF1 reference is.
- The terminator's 6 nt linker is shorter than the 10–20 nt recommended, a
  deliberate trade inside the 50 bp budget, spent on the efficiency element
  because its length carries the larger effect.
- Because (TA)₁₃ is a 26 bp tandem repeat shared by both cassettes, the
  assembled loci are worth confirming by colony PCR.
- The tandem NLS is a 33 bp exact direct repeat, because both GGSG–PKKKRKV
  units ended up with identical codons. It is the longest direct repeat in
  every construct, longer than the (TA)₁₃ tract, and recoding the second copy
  synonymously would have removed it for nothing. It is the other thing the
  colony PCR above is checking.
- The matched comparison set for the NLS also listed an NLS-free
  passive-distribution control and a bipartite comparator, neither of which was
  built, so the tandem choice is reasoned rather than measured against its
  alternatives.
- ymUkG1 is less widely used than EGFP, so there are fewer published yeast
  protocols to fall back on.

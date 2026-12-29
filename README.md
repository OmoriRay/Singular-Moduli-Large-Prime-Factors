# Distinct Large Prime Divisors of Hilbert Class Polynomial Values

Companion preprints [Paper 5](https://doi.org/10.5281/zenodo.25656611) and [Paper 11](https://doi.org/10.5281/zenodo.25683084) provide context. Neither is used as a proof input.

Version 2.0.0, December 29, 2026.

**Sole responsible author** omoriray

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25741736.svg)](https://doi.org/10.5281/zenodo.25741736)

[Preprint](paper/main.pdf) | [Submission](paper/tlms-submission.pdf) | [Source](paper/main.tex) | [Certificates](scripts/verify_certificates.py)

## Results

Fix a rational number $\alpha$ that is not a singular modulus. For each negative fundamental discriminant $D$ in $X<|D|\le 2X$, put $U_D=|\operatorname{Num} H_D(\alpha)|$, with the numerator taken in lowest terms. We seek a different prime divisor of $U_D$ for each retained $D$.

Write $L=\log X$ and $J=\log L$.

- **Theorem A** gives $p_D>Y$ for $Y=o(XL)$ with at most $O_{\alpha,\varepsilon}(X/L^{1-\varepsilon}+\pi(Y))$ omissions for every fixed $\varepsilon>0$.
- **Theorem B** gives $p_D>Y$ with $O_\alpha(X/\sqrt L+X(Y/X)^{5/8}/(LJ^{3/4}))$ omissions for $0\le Y\le XL^{8/5}J^{6/5}$. Every $Y=o(XL^{8/5}J^{6/5})$ costs $o(X)$ omissions. In particular $Y=XL^{8/5}J$ costs $O_\alpha(X/J^{1/8})$.
- **Theorem C** bounds the total weight at excluded primes and good supersingular primes up to $Z=X^\theta$ by $O_{\alpha,\theta}(X^{3/2})$ for $1<\theta<4/3$. The Hall defect on the retained family is $O_{\alpha,\theta,\varepsilon}(X^{3/2-\theta/2}L^\varepsilon)$, giving exponent $9/10$ at $\theta=6/5$.
- **Theorem D** gives one injection on a fixed set of relative natural density one. For $N=|D|$, it satisfies $p_D/(N(\log N)^{8/5}\log\log N)\to\infty$ and can simultaneously respect any prescribed sequence of dyadic thresholds of the little-oh order in Theorem B.

The proof treats the marked deformation discs at 2 and 3 explicitly. Ordinary supporting primes are counted by abelian extensions of fields of torsion lines, a divisor sum and a fourth power of a Chebyshev polynomial. Independent choices at the remaining weak edges give summable normalized collision counts across blocks.

The results are unconditional. The only ineffective step is the archimedean dispersal argument in Lemma 2.2, including class number growth via Siegel. The aggregate estimate in Proposition 4.1 is effective.

## Reproduce in PowerShell

Run from the repository root with Tectonic 0.17.0, Node.js 22 or later and Python 3.10 or later. The certificate program uses only the Python standard library.

~~~powershell
$env:FONTCONFIG_FILE = (Resolve-Path .github/fonts.conf).Path
tectonic --keep-logs paper/main.tex
tectonic --keep-logs paper/tlms-submission.tex
node scripts/ascii-pdf.mjs
python scripts/verify_certificates.py
node .github/check.mjs
~~~

The PDF conversion preserves decoded content and makes both files ASCII. The repository check reads the two TeX logs, compares the sources and decoded PDF page commands, checks the citations and metadata, and reruns the certificate program. CI also compares the rebuilt page commands with the committed PDFs.

The finite tests cover 24 class polynomials, five rational centers, ordinary reduction, matchings, twelve ramified discs, quaternion commutators and cutoff inequalities. The test at $D=-39$ and $p=13$ includes four roots in one nonelliptic residue disc. The suite also checks stabilizers and diagonal ratios for every divisor of every modulus through 24, the fourth powers of $U_m$ for $0\le m\le12$ in the monomial basis, and the threshold and collision exponents using exact fractions. These examples do not prove the asymptotic estimates.

## Methodology and AI assistance

omoriray is the sole responsible author. OpenAI Codex assisted with proof development, source checks, English drafting and revision, and computational verification. Section 1.1 describes the methodology and the limits of the finite checks.

# Distinct Large Prime Divisors of Hilbert Class Polynomial Values

The local estimates used here come from [Paper 5](https://doi.org/10.5281/zenodo.25656611) and [Paper 11](https://doi.org/10.5281/zenodo.25683084), both cited at v4.1.0.

Version 1.0.0, December 29, 2026.

**Sole responsible author** omoriray

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25741736.svg)](https://doi.org/10.5281/zenodo.25741736)

[Preprint](paper/main.pdf) | [Submission](paper/tlms-submission.pdf) | [Source](paper/main.tex) | [Certificates](scripts/verify_certificates.py)

## Results

Fix a rational number $\alpha$ that is not a singular modulus. For each negative fundamental discriminant $D$ in $X<|D|\le 2X$, put $U_D=|\operatorname{Num} H_D(\alpha)|$, with the numerator taken in lowest terms. We seek a different prime divisor of $U_D$ for each retained $D$.

- **Theorem A** gives an injection with $p_D>Y$ for every $Y=o(X\log X)$. At most $O_\alpha(X/(\log X)^{2/3}+\pi(Y))$ discriminants are omitted.
- **Theorem B** gives the same distinctness for $p_D>CX\log X$ with $o_{\alpha,C}(X)$ omissions for each fixed $C>0$. The proof counts ordinary supporting primes using Frobenius on torsion lines and effective Sato-Tate.
- **Theorem C** bounds the total weight at excluded primes and at good supersingular primes up to $Z=X^\theta$ by $O_{\alpha,\theta}(X^{3/2})$ for $1<\theta<4/3$. At $\theta=6/5$ the Hall defect on the retained family is $O_\alpha(X^{9/10}(\log X)^{1/3})$. Earlier deletions are counted separately.

The results are unconditional and ineffective. Section 6.1 identifies the dependencies on Paper 5, Theorem E, class number growth and archimedean dispersal.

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

The finite tests cover 24 class polynomials, five rational centers, ordinary reduction, matchings, twelve ramified discs, quaternion commutators and cutoff inequalities. The test at $D=-39$ and $p=13$ includes four roots in one nonelliptic residue disc. These examples do not prove the asymptotic estimates.

## Methodology and AI assistance

omoriray is the sole responsible author. OpenAI Codex assisted with proof development, source checks, English drafting and revision, and computational verification. Section 1.1 describes the methodology and the limits of the finite checks.

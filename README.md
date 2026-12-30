# Distinct Large Prime Divisors of Hilbert Class Polynomial Values

Companion preprints [Paper 5](https://doi.org/10.5281/zenodo.25656611) and [Paper 11](https://doi.org/10.5281/zenodo.25683084) provide context. Neither is used as a proof input.

Version 2.0.0, December 29, 2026.

**Sole responsible author** omoriray

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25741736.svg)](https://doi.org/10.5281/zenodo.25741736)

[Preprint](paper/main.pdf) | [Submission](paper/tlms-submission.pdf) | [Source](paper/main.tex) | [Certificates](scripts/verify_certificates.py)

**Local research draft.** The version, date and DOI above identify the published baseline. The stronger bounds below are under review.

## Results

Fix a rational number $\alpha$ that is not a singular modulus. For each negative fundamental discriminant $D$ in $X<|D|\le 2X$, put $U_D=|\operatorname{Num} H_D(\alpha)|$, with the numerator taken in lowest terms. We seek a different prime divisor of $U_D$ for each retained $D$.

Write $L=\log X$, $J=\log L$, $R=\max(1,Y/X)$ and $H(X)=XL^{5/2}/J^3$.

- **Theorem A** gives $p_D>Y$ for $Y=o(XL)$ with at most $O_{\alpha,\varepsilon}(X/L^{1-\varepsilon}+\pi(Y))$ omissions for every fixed $\varepsilon>0$.
- **Theorem B** gives $p_D>Y$ with $O_\alpha(X/L+XR^{2/5}/L+XRJ^3/L^{5/2})$ omissions for $0\le Y\le H(X)$. Every $Y=o(H(X))$ costs $o(X)$ omissions. At $Y=XL^{5/2}/J^4$ the cost is $O_\alpha(X/J)$. At $Y=XL^{5/2-\varepsilon}$ it is $O_{\alpha,\varepsilon}(X/L^{2\varepsilon/5})$ for fixed $0<\varepsilon\le5/2$.
- **Theorem C** bounds the total weight at excluded primes and good supersingular primes up to $Z=X^\theta$ by $O_{\alpha,\theta}(X^{3/2})$ for $1<\theta<4/3$. The Hall defect on the retained family is $O_{\alpha,\theta,\varepsilon}(X^{3/2-\theta/2}L^\varepsilon)$, giving exponent $9/10$ at $\theta=6/5$.
- **Theorem D** gives a single injection on a set of relative natural density one for each prescribed sequence $Y_j=o(H(2^j))$. For $N=|D|$ it satisfies $p_D(\log\log N)^4/(N(\log N)^{5/2})\to\infty$. In block $2^j<N\le 2^{j+1}$ it also gives $p_D>Y_j$ and $p_D/Y_j\to\infty$ along positive thresholds.

## Analytic inputs and range

The stronger B and D are unconditional consequences of two recent preprint results. [Cureton and Thorner, Theorem 1.1](https://hexagonmath.org/pdf/2610.00200v2) supplies the zero-free half-plane required by [Frei, Sofos and Widmer, Theorem 1.1](https://arxiv.org/abs/2610.18491v2). We use the written statements and make no claim of equivalence with a Lean formalization. Independently, Dedekind GRH alone gives the same conclusions by classical Chebotarev.

At $d=q$ the scalar fixed field is Galois of degree comparable to $q^3$. Complete splitting over $\mathbb Q$ gives an error $O_\alpha(W^{31/32}L)$ for $q\le3L^{5/4}$. On a block of scale $XU$, split at index $V=U^{3/10}$ and cap the Chebyshev parameter at a small multiple of $\sqrt L/J$ in [Thorner, Proposition 2.1](https://arxiv.org/abs/2002.10450v5). The number of supporting ordinary primes satisfies $P(Y)\ll_\alpha X/L+XR^{2/5}/L+XRJ^3/L^{5/2}$ for $0\le Y\le XL^{5/2}$. The cap contributes order $X$ to this upper bound at $Y=H(X)$. The density-one conclusion requires the little-oh range in this argument.

At primes up to $L$, the first $\lceil L^{1/8}\rceil$ layers of depth cost $o(h(D)L)$ per discriminant. Bounding the remaining weight separately and using a ninth negative moment gives at most $P(Y)+O_\alpha(XJ/L^{9/8})$ omissions including the Hall defect.

**Classical alternative.** Without either preprint or GRH, torsion lines and a small-divisor sum give $O_\alpha(X/\sqrt L+X(Y/X)^{5/8}/(LJ^{3/4}))$ omissions up to $H_0(X)=XL^{8/5}J^{6/5}$. At $Y=XL^{8/5}J$ the cost is $O_\alpha(X/J^{1/8})$. The global injection then works for $Y_j=o(H_0(2^j))$ with $p_D/(N(\log N)^{8/5}\log\log N)\to\infty$. Theorems A and C also require neither preprint nor GRH.

The proof treats the marked deformation discs at 2 and 3 explicitly. Independent choices at weak edges give summable normalized collision counts across blocks. The only ineffective step is the archimedean dispersal argument in Lemma 2.2, including class number growth via Siegel. The aggregate estimate in Proposition 4.1 is effective.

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

The finite tests cover 24 class polynomials, five rational centers, ordinary reduction, matchings, twelve ramified discs, quaternion commutators and cutoff inequalities. The test at $D=-39$ and $p=13$ includes four roots in one nonelliptic residue disc. The suite checks stabilizers and diagonal ratios through modulus 24, the scalar kernel and its index, and fourth powers of $U_m$ through $m=12$. Exact fractions and mutations test both thresholds, the degree cap and decay terms, fixed-power rates, Hall losses and global exponents. These checks do not prove asymptotic estimates or validate external theorems.

## Methodology and AI assistance

omoriray is the sole responsible author. OpenAI Codex assisted with proof development, source checks, English drafting and revision, and computational verification. Section 1.1 describes the methodology and the limits of the finite checks.

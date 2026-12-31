# Distinct Large Prime Divisors of Hilbert Class Polynomial Values

Companion preprints [Paper 5](https://doi.org/10.5281/zenodo.25656611) and [Paper 11](https://doi.org/10.5281/zenodo.25683084) provide context. Neither is used as a proof input.

Version 4.0.0 candidate, December 31, 2026. **Pending independent review.**

**Sole responsible author** omoriray

The published baseline is v3.0.0 at `8873c29`. The [concept DOI for published versions](https://doi.org/10.5281/zenodo.25741736) does not identify this candidate.

[Preprint](paper/main.pdf) | [Submission](paper/tlms-submission.pdf) | [Source](paper/main.tex) | [Certificates](scripts/verify_certificates.py)

## Results

Fix a rational number $\alpha$ that is not a singular modulus. For each negative fundamental discriminant $D$ in $X<|D|\le 2X$, put $U_D=|\operatorname{Num} H_D(\alpha)|$, with the numerator taken in lowest terms. We seek a different prime divisor of $U_D$ for each retained $D$.

Write $L=\log X$, $J=\log L$, $R=\max(1,Y/X)$ and $H(X)=XL^{5/2}$.

- **Theorem A** gives $p_D>Y$ for $Y=o(XL)$ with at most $O_{\alpha,\varepsilon}(X/L^{1-\varepsilon}+\pi(Y))$ omissions for every fixed $\varepsilon>0$.
- **Theorem B** uses the two OpenAI preprints below. For $0\le Y\le H(X)$ the omission bound is $O_\alpha(X/L+XR^{2/5}/L)$. It gives $o(X)$ for $Y=o(H(X))$ and only $O_\alpha(X)$ at equality. At $Y=H(X)/J$ it gives $O_\alpha(X/J^{2/5})$, and at $Y=XL^{5/2-\varepsilon}$ it gives $O_{\alpha,\varepsilon}(X/L^{2\varepsilon/5})$ for fixed $0<\varepsilon\le5/2$.
- **Theorem C** bounds the total weight at excluded primes and good supersingular primes up to $Z=X^\theta$ by $O_{\alpha,\theta}(X^{3/2})$ for $1<\theta<4/3$. The Hall defect on the retained family is $O_{\alpha,\theta,\varepsilon}(X^{3/2-\theta/2}L^\varepsilon)$, giving exponent $9/10$ at $\theta=6/5$.
- **Theorem D** uses the same inputs. For any nonnegative $Y_j=o(H(2^j))$ a single injection on a set of relative natural density one satisfies $p_D\log\log N/(N(\log N)^{5/2})\to\infty$ for $N=|D|$. In block $X_j=2^j<N\le2X_j$ it gives $p_D>Y_j$ and $p_D/Y_j\to\infty$ along positive thresholds. With $H_j=H(X_j)$ and $J_j=\log\log X_j$ the proof uses $\max\{\sqrt{Y_j H_j},H_j/\sqrt{J_j}\}=o(H_j)$.

## Analytic inputs and range

The new bounds rely on the written statements at OpenAI Math revision 25d68c071b4859f800ddbe07a3d51f37830104d2. Their proofs have not been independently verified here. We make no claim of equivalence with Lean formalizations or of exhaustive priority.

- [December 19, Theorems 1.3 and 11.17](https://raw.githubusercontent.com/openai/math/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/The-Riemann-hypothesis-for-elliptic-curves-over-Q-and-their-symmetric-powers-December-19-2026/build/main.tex) give the critical line for every positive symmetric power of the non-CM curve. The arithmetic variable $s$ corresponds to the unitary variable $u=s-m/2$.
- [December 11, Theorem 1.1](https://raw.githubusercontent.com/openai/math/25d68c071b4859f800ddbe07a3d51f37830104d2/preprints/The-extended-Riemann-hypothesis-for-Dedekind-zeta-functions-December-11-2026/build/main.tex) supplies the case $m=0$ over the rationals and Dedekind GRH for the scalar fixed fields. Classical Chebotarev bounds complete splitting by $O_\alpha(W/(Lq^3))$ for $q\le3L^{5/4}$.
- [Thorner, Theorem 1.3](https://arxiv.org/pdf/2002.10450v5#page=3) then gives the endpoint count $O_\alpha(W\eta^3/L+W^{3/4})$. On $XU<p\le W=2XU$ split the index at $V=U^{3/10}$. The two main costs are each $O_\alpha(XU^{2/5}/L)$. The angle errors sum geometrically to $O_\alpha(X^{3/4}L^{15/8})=o(X/L)$.

**Separate v3 argument.** Put $H_3(X)=XL^{5/2}/J^3$. [Cureton and Thorner, Theorem 1.1](https://hexagonmath.org/pdf/2610.00200v2) supplies the zero-free half-plane for [Frei, Sofos and Widmer, Theorem 1.1](https://arxiv.org/abs/2610.18491v2). Alternatively assume Dedekind GRH alone for classical Chebotarev. Both versions use [Thorner, Proposition 2.1](https://arxiv.org/abs/2002.10450v5) with a Chebyshev degree cap. For $0\le Y\le H_3(X)$ the cost is $O_\alpha(X/L+XR^{2/5}/L+XRJ^3/L^{5/2})$, hence $o(X)$ for $Y=o(H_3(X))$. The cost at $H_3(X)/J$ is $O_\alpha(X/J)$. For $Y_j=o(H_3(2^j))$ the global ratio $p_D(\log\log N)^4/(N(\log N)^{5/2})$ tends to infinity.

At primes up to $L$, the first $\lceil L^{1/8}\rceil$ layers of depth cost $o(h(D)L)$ per discriminant. Bounding the remaining weight separately and using a ninth negative moment gives at most $P(Y)+O_\alpha(XJ/L^{9/8})$ omissions including the Hall defect.

**Classical alternative.** Without any of these preprints or GRH, torsion lines and a small-divisor sum give $O_\alpha(X/\sqrt L+X(Y/X)^{5/8}/(LJ^{3/4}))$ omissions up to $H_0(X)=XL^{8/5}J^{6/5}$. At $Y=XL^{8/5}J$ the cost is $O_\alpha(X/J^{1/8})$. The global injection then works for $Y_j=o(H_0(2^j))$ with $p_D/(N(\log N)^{8/5}\log\log N)\to\infty$. Theorems A and C also use none of these inputs.

The proof treats the marked deformation discs at 2 and 3 explicitly. Independent choices at weak edges give summable normalized collision counts across blocks. The only ineffective step is the archimedean dispersal argument in Lemma 2.2, including class number growth via Siegel. The aggregate estimate in Proposition 4.1 is effective.

## Reproduce in PowerShell

With the TeX resources cached, run from the repository root with Tectonic 0.17.0, Node.js 22 or later and Python 3.10 or later. The certificate program uses only the Python standard library.

~~~powershell
$env:FONTCONFIG_FILE = (Resolve-Path .github/fonts.conf).Path
tectonic -C --keep-logs paper/main.tex
tectonic -C --keep-logs paper/tlms-submission.tex
node scripts/ascii-pdf.mjs
python scripts/verify_certificates.py
node .github/check.mjs
~~~

The PDF conversion preserves decoded content and makes both files ASCII. The repository check reads the two TeX logs, compares the sources and decoded PDF page commands, checks the citations and metadata, and reruns the certificate program. CI also compares the rebuilt page commands with the committed PDFs.

The finite tests cover 24 class polynomials, five rational centers, ordinary reduction, matchings, twelve ramified discs, quaternion commutators and cutoff inequalities. The test at $D=-39$ and $p=13$ includes four roots in one nonelliptic residue disc. The suite checks stabilizers and diagonal ratios through modulus 24, the scalar kernel and its index, and fourth powers of $U_m$ through $m=12$. Exact fractions and mutations test all three scales, the degree cap and decay terms, the summed angle error, fixed-power rates, threshold inflation, Hall losses and collision exponents. Small graphs check strict thresholds and collisions within and across blocks. These checks do not prove asymptotic estimates or validate external theorems.

## Methodology and AI assistance

omoriray is the sole responsible author. OpenAI Codex assisted with proof development, source checks, English drafting and revision, and computational verification. Section 1.1 describes the methodology and the limits of the finite checks.

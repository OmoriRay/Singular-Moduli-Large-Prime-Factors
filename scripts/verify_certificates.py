"""Finite certificates using outward-rounded integer intervals."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import factorial, gcd, isqrt

checks = 0
mutations = Counter()


def check(condition, reason):
    global checks
    if not condition:
        raise AssertionError(reason)
    checks += 1


def reject(category, test, *args):
    try:
        test(*args)
    except AssertionError:
        mutations[category] += 1
    else:
        raise AssertionError(f"mutation survived: {test.__name__}")


S = 10**130


class I:
    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    def __add__(x, y):
        return I(x.lo+y.lo, x.hi+y.hi)

    def __neg__(x):
        return I(-x.hi, -x.lo)

    def __mul__(x, y):
        a = [i*j for i in (x.lo, x.hi) for j in (y.lo, y.hi)]
        return I(min(a)//S, -(-max(a)//S))

    def __truediv__(x, n):
        return I(x.lo//n, -(-x.hi//n))


def integer(n):
    return I(n*S, n*S)


def atan_inv(n):
    t = integer(0)
    terms = 100
    for k in range(terms):
        t += integer((-1)**k) / ((2*k+1)*n**(2*k+1))
    power = 2*terms+1
    check(n > 1 and terms % 2 == 0 and S < power*n**power, "atan remainder")
    return t + I(0, 1)  # alternating remainder


PI = integer(16)*atan_inv(5) + integer(-4)*atan_inv(239)
ONE = (integer(1), integer(0))
ZERO = (integer(0), integer(0))


def mul(z, w):
    a, b = z
    c, d = w
    return a*c + -(b*d), a*d + b*c


def add(z, w):
    return z[0]+w[0], z[1]+w[1]


def exponential(z):
    check(sum(max(abs(x.lo), abs(x.hi)) for x in z) < S, "Taylor domain")
    v = ONE
    degree = 96
    for n in range(degree, 0, -1):
        a, b = mul(v, z)
        v = add(ONE, (a/n, b/n))
    # Successive omitted terms have ratio at most 1/(degree+2).
    check(2*S < factorial(degree+1), "exponential remainder")
    v = add(v, (I(-1, 1),)*2)
    for _ in range(6):
        v = mul(v, v)
    return v


def series():
    # Multiply E4^3 by the reciprocal Euler product through degree 120.
    n = 120
    e = [1]+[240*sum(d**3 for d in range(1, k+1) if k % d == 0)
             for k in range(1, n+1)]
    a = e
    for _ in range(2):
        a = [sum(a[j]*e[i-j] for j in range(i+1)) for i in range(n+1)]
    for k in range(1, n+1):
        for _ in range(24):
            for j in range(k, n+1):
                a[j] += a[j-k]
    check(a[:4] == [1, 744, 196884, 21493760], "Fourier normalization")
    return a


J = series()

# Sum d^3 r^d/(1-r^d) using 1-r^d >= 1-r. The Euler product
# is bounded below by 1-sum r^n by induction on partial products.
r = F(1, 10)
e4 = 1 + 240*r*(1+4*r+r*r)/(1-r)**5
euler = 1 - r/(1-r)
check(euler > 0 and e4**3/euler**24 < 3350000 < 10**10, "qj majorant")


def singular(N, A, B):
    t = isqrt(N*S*S)
    w = (PI*I(t, t+1)/(64*A), PI*integer(B)/(64*A))
    inv = exponential(w)
    q = exponential(tuple(-x for x in w))
    value = ZERO
    for a in reversed(J):
        value = add(mul(value, q), (integer(a), integer(0)))
    # |qj| < 10^10 on |q|=1/10, |q|<1/200 at reduced forms.
    check(200**2*sum(max(x.lo**2, x.hi**2) for x in q) < S*S, "q radius")
    tail = 1 + 2*10**10*S//20**len(J)
    check(19*20**len(J)*tail >= 20*10**10*S, "Fourier remainder")
    return mul(inv, add(value, (I(-tail, tail),)*2))


def fundamental(D):
    if D % 4 == 1:
        d = D
    elif D % 4 == 0 and (D//4) % 4 in (2, 3):
        d = D//4
    else:
        return False
    return all(d % (k*k) for k in range(2, isqrt(-d)+1))


def forms(D):
    for a in range(1, isqrt(-D//3)+1):
        for b in range(-a, a+1):
            c, r = divmod(b*b-D, 4*a)
            if r or a > c or (b < 0 and (abs(b) == a or a == c)):
                continue
            check(gcd(a, b, c) == 1 and b*b-4*a*c == D, "primitive form")
            yield a, b


def unique_real(z):
    x, y = z
    m = x.hi//S
    check(-(-x.lo//S) == m and y.lo <= 0 <= y.hi, "coefficient isolation")
    return m


def hilbert(D):
    coeff = [ONE]  # descending powers
    for a, b in forms(D):
        root = tuple(-x for x in singular(-D, a, b))
        coeff = [add(x, mul(root, y)) for x, y in zip(coeff+[ZERO], [ZERO]+coeff)]
    H = list(map(unique_real, coeff))
    check(len(H) > 1 and H[0] == 1, "monicity")
    return H


def evaluate(H, x):
    v = 0
    for c in H:
        v = v*x+c
    return v


def certify_value(H, a, b, value):
    y = evaluate(H, F(a, b))
    check(y != 0 and y.denominator == b**(len(H)-1) and
          abs(y.numerator) == value and gcd(value, b) == 1, "reduced numerator")


def numerator(H, a, b):
    signed = sum(c*a**(len(H)-1-i)*b**i for i, c in enumerate(H))
    certify_value(H, a, b, abs(signed))
    for p in range(2, b+1):
        if b % p == 0:
            check(signed % p == pow(a, len(H)-1, p), "denominator primes")
    return abs(signed)


def primes_to(n):
    sieve = bytearray([1])*(n+1)
    for p in range(2, n+1):
        if sieve[p]:
            yield p
            for j in range(p*p, n+1, p):
                sieve[j] = 0


def matching(graph):
    owner = {}

    def augment(d, seen):
        for p in graph[d]:
            if p in seen:
                continue
            seen.add(p)
            if p not in owner or augment(owner[p], seen):
                owner[p] = d
                return True
        return False

    for d in graph:
        augment(d, set())
    check(len(set(owner.values())) == len(owner) and
          all(p in graph[d] for p, d in owner.items()), "matching")
    return owner


def maximum_size(graph):
    owner = matching(graph)
    # Cover by unreached left vertices and reached right vertices.
    left = set(graph)-set(owner.values())
    while True:
        right = {p for D in left for p in graph[D]}
        reach = {D for p, D in owner.items() if p in right}
        if reach <= left:
            break
        left |= reach
    check(len(graph)-len(left)+len(right) == len(owner), "vertex cover")
    return len(owner)


CENTERS = [(1, 2), (5, 6), (13, 7), (1000, 1), (44, 1)]


def good(a, b, p):
    return p >= 5 and a*b*(a-1728*b) % p != 0


def trace(a, b, p):
    check(good(a, b, p), "bad reduction or elliptic residue")
    k = a*pow(1728*b-a, -1, p) % p
    A, B = 3*k % p, 2*k % p
    disc = (4*A**3+27*B**2) % p
    check(disc and (1728*4*A**3*b-a*disc) % p == 0, "j invariant")
    counts = bytearray(p)
    for y in range(p):
        counts[y*y % p] += 1
    points = 1+sum(counts[(x**3+A*x+B) % p] for x in range(p))
    t = p+1-points
    check(t*t < 4*p, "Hasse")
    return t


def ordinary(D, p, t, index):
    check(t % p and index > 0 and 4*p-t*t == -D*index**2
          and 4*p >= -D, "ordinary index")


def graph_tests(polys, primes, a, b):
    graph, owners, residual = {}, {}, {}
    # An extra prime for 5/6. Prove its primality by trial division.
    extra = 6014641
    check(all(extra % d for d in range(2, isqrt(extra)+1)), "extra prime")
    for D, H in polys.items():
        value = numerator(H, a, b)
        graph[D] = [p for p in primes+[extra] if value % p == 0]
        for p in graph[D]:
            while value % p == 0:
                value //= p
            if not good(a, b, p):
                continue
            t = trace(a, b, p)
            if not t:
                continue
            v = isqrt((4*p-t*t)//(-D))
            ordinary(D, p, t, v)
            reject("ordinary index", ordinary, -D, p, t, v)
            if p == extra:
                check((D, t, v) == (-15, 3698, 832), "extra prime trace")
            check(owners.setdefault(p, D) == D, "two ordinary owners")
        residual[D] = value
    check(len(set(owners.values())) >= 2, "distinct ordinary CM fields")
    if (a, b) == (5, 6):
        check(extra in owners, "extra ordinary prime")
    explicit = maximum_size(graph)
    # All remaining prime vertices are private leaves. Collapse each
    # nonempty group to the symbol for its least prime divisor.
    for D, u in residual.items():
        check(all(gcd(u, v) == 1 for E, v in residual.items() if E != D),
              "private residual primes")
        if u > 1:
            graph[D].append(("least", u))
    full = maximum_size(graph)
    print(f"j={a}/{b}: {len(owners)} ordinary primes, "
          f"{explicit} explicit, full maximum {full}/{len(polys)}")
    return explicit, full


def determinant(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1)**i*x*determinant([r[:i]+r[i+1:] for r in M[1:]])
               for i, x in enumerate(M[0]))


def divisible(n, p, exponent):
    check(n > 0 and n % p**exponent == 0, "commutator divisibility")


def quaternion(p, d, r):
    # i^2=-d, j^2=-p, ij=-ji, w=(1+i)/2, u=i^{-1}(r+j).
    # Basis 1,w,u,wu. Check the presentation and trace discriminant.
    check(d % 4 == 3 and (r*r+p) % d == 0 and
          pow(-d, (p-1)//2, p) == p-1, "order parameters")

    def multiply(x, y):
        # Ambient coordinates on 1,i,j,ij.
        a, b, c, e = x
        A, B, C, E = y
        return (a*A-d*b*B-p*c*C-d*p*e*E, a*B+b*A+p*(c*E-e*C),
                a*C+c*A+d*(e*B-b*E), a*E+e*A+b*C-c*B)

    w = (F(1, 2), F(1, 2), 0, 0)
    u = (0, F(-r, d), 0, F(-1, d))
    basis = [(1, 0, 0, 0), w, u, multiply(w, u)]
    gram = []
    for x in basis:
        row = []
        for y in basis:
            a, b, c, e = multiply(x, y)
            # Invert the basis change to 1,w,u,wu.
            coords = (a-b+r*e-r*c, 2*(b-r*e), -d*e-c, 2*c)
            check(all(z.denominator == 1 for z in coords), "order closure")
            row.append(2*a)
        gram.append(row)
    check(abs(determinant(gram)) == p*p, "maximal order discriminant")

    def pure(x):
        b, c, e = x
        # Coordinates of 2x-tr(x) on i,j,ij, multiplied by d.
        return d*b-r*(2*c+e), d*e, -(2*c+e)

    def dot(x, y):
        return sum(a*b*c for a, b, c in zip(x, y, (d, p, d*p)))

    def Q(x):
        v = pure(x)
        return dot(v, v)//(d*d)

    # Direct multiplication of pure quaternions gives [x,y].
    for m in range(1, 5):
        tight = False
        for x in [(1, 0, 0), (1, 1, 1), (1, -2, 1)]:
            for z in product(range(-1, 2), repeat=3):
                y = tuple(a+p**(m-1)*b for a, b in zip(x, z))
                a, b, c = pure(x)
                A, B, C = pure(y)
                comm = (p*(b*C-c*B), d*(c*A-a*C), a*B-b*A)
                n, rem = divmod(dot(comm, comm), 4*d**4)
                check(rem == 0 and 4*n*d**4 ==
                      Q(x)*Q(y)*d**4-dot(pure(x), pure(y))**2, "norm identity")
                if n:
                    divisible(n, p, 2*m-1)
                    reject("corrupt norm", divisible, n+p**(2*m-2), p, 2*m-1)
                    if n % p**(2*m):
                        tight = True
                        reject("sharp exponent", divisible, n, p, 2*m)
        check(tight, "sharp exponent")

    def directions(N):
        # dQ=(db-r(2c+e))^2+p(2c+e)^2+dp e^2 gives finite bounds.
        h, k = isqrt(N//p), isqrt(d*N//p)
        bound = (isqrt(d*N)+abs(r)*k)//d
        reps = set()
        for e in range(-h, h+1):
            for f in range(-k, k+1):
                if (f-e) % 2:
                    continue
                for b in range(-bound, bound+1):
                    x = (b, (f-e)//2, e)
                    if gcd(*x) == 1 and Q(x) == N:
                        reps.add(min(x, tuple(-i for i in x)))
        return reps

    return directions


def multiplicity(roots, directions):
    check(0 < roots <= 2*directions, "ramified multiplicity")


def ramified(polys, primes, at13):
    cases = 0
    four_root = []
    for D, H in polys.items():
        for p in primes:
            if p > -D:
                break
            if p < 5 or D % p:
                continue
            for j in range(p):
                if j in (0, 1728 % p) or evaluate(H, j) % p:
                    continue
                # Coefficients of H(j+T), in ascending order.
                shift = []
                for a in H:
                    shift = [x*j+y for x, y in zip(shift+[0], [a]+shift)]
                if (D, p, j) == (-39, 13, 5):
                    for c, v in zip(shift, [2, 2, 1, 1, 0], strict=True):
                        check(c % p**v == 0 and c % p**(v+1) != 0,
                              "H_-39(5+T) coefficient valuation")
                m = next(i for i, c in enumerate(shift) if c % p)
                check(m % 2 == 0 and shift[0] % p**(m//2+1) != 0 and
                      all(c % p**((m-i+1)//2) == 0
                          for i, c in enumerate(shift[:m])), "slope -1/2")
                if p != 13:
                    check(m == 2, "two-root disc")
                else:
                    n = len(at13(-D))
                    multiplicity(m, n)
                    if m > 2:
                        four_root.append((D, j, m, n))
                        reject("missing direction", multiplicity, m, n-1)
                cases += 1
    check(four_root == [(-39, 5, 4, 2)], "four-root disc")
    check(cases == 12, "ramified coverage")
    print(f"{cases} nonelliptic ramified discs, including four roots at p=13")


def feasible(t):
    return (1-t/2 < F(1, 2) and F(1, 2)+3*t/4 < F(3, 2)
            and 1+t/4 < F(3, 2))


def balance(t):
    check(feasible(t) and 3*t/4 == F(3, 2)-t/2 == F(9, 10), "balance")


def stabilizer_sizes(order, index, kernel, units, fibers):
    check(order == index * fibers.total(), "line-pair index")
    check(set(fibers) == units, "ratio surjectivity")
    check(set(fibers.values()) == {kernel}, "ratio kernel and cosets")


def ratio_values(q, ratios):
    for (a, c), x in ratios.items():
        check(x * c % q == a % q, "diagonal ratio")
        if a == c:
            check(x == 1 % q, "scalar kernel")


def ratio_products(q, ratios):
    # Upper triangular products multiply diagonals independently of the shear.
    for (a, c), x in ratios.items():
        for (u, w), y in ratios.items():
            check(ratios[a*u % q, c*w % q] == x*y % q, "ratio product")


def scalar_quotient(q, units, order, kernel):
    check(kernel == {(a, 0, a) for a in units}, "scalar kernel at full level")
    degree = F(q**3)
    for p in primes_to(q):
        if q % p == 0:
            degree *= 1-F(1, p*p)
    check(order == degree*len(kernel), "projective degree")


def torsion_tests():
    cases = 0
    for q in range(1, 25):
        units = {a for a in range(q) if gcd(a, q) == 1}
        ratios = {(a, c): a*pow(c, -1, q) % q for a, c in product(units, repeat=2)}
        ratio_values(q, ratios)
        if q > 2:
            reject("first projection", ratio_values, q, {(a, c): a for a, c in ratios})
        ratio_products(q, ratios)
        reject("ratio product", ratio_products, q, {**ratios, (1 % q, 1 % q): q})
        psi = q
        for p in primes_to(q):
            if q % p == 0:
                psi = psi // p * (p+1)
        # Enumerate invertible matrices and retain those fixing the first line.
        order = 0
        triangular = []
        for a, b, lower, c in product(range(q), repeat=4):
            if gcd(a*c-b*lower, q) == 1:
                order += 1
                if lower == 0:
                    triangular.append((a, b, c))
        for d in range(1, q+1):
            if q % d:
                continue
            fibers = Counter(ratios[a, c] for a, b, c in triangular if b % d == 0)
            kernel = len(units) * (q//d)
            stabilizer_sizes(order, psi*d, kernel, units, fibers)
            reject("line index", stabilizer_sizes, order, psi*d+1, kernel, units, fibers)
            reject("ratio kernel", stabilizer_sizes, order, psi*d, kernel+1, units, fibers)
            if d == q:
                full = {(a, b, c) for a, b, c in triangular
                        if b % d == 0 and ratios[a, c] == 1 % q}
                scalar_quotient(q, units, order, full)
                reject("projective degree", scalar_quotient, q, units, order+1, full)
                if q > 1:
                    reject("shear", scalar_quotient, q, units, order, full | {(1, 1, 1)})
            cases += 1
    check(cases == 84, "stabilizer coverage")
    print(f"{cases} line-pair stabilizers through modulus 24")


def polynomial_product(a, b):
    result = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i+j] += x*y
    return result


def fourth_power(m, coeffs, basis):
    check(len(coeffs) == 4*m+1 and all(c >= 0 for c in coeffs), "positive expansion")
    check(coeffs[0] == m+1, "Sato-Tate integral")
    check(sum((j+1)*c for j, c in enumerate(coeffs)) == (m+1)**4, "endpoint value")
    square = polynomial_product(basis[m], basis[m])
    rhs = [0]*len(coeffs)
    for j, c in enumerate(coeffs):
        for i, v in enumerate(basis[j]):
            rhs[i] += c*v
    check(rhs == polynomial_product(square, square), "monomial identity")


def chebyshev_tests():
    # Polynomials in t = 2 cos(theta), ascending powers, via the recurrence.
    basis = [[1], [0, 1]]
    for _ in range(2, 49):
        row = [0] + basis[-1]
        for i, c in enumerate(basis[-2]):
            row[i] -= c
        basis.append(row)
    for m in range(13):
        coeffs = [0]*(4*m+1)
        for a, b in product(range(0, 2*m+1, 2), repeat=2):
            for j in range(abs(a-b), a+b+1, 2):
                coeffs[j] += 1
        fourth_power(m, coeffs, basis)
        for j in range(len(coeffs)):
            altered = coeffs.copy()
            altered[j] += 1
            reject("fourth power", fourth_power, m, altered, basis)
        if m:
            # Preserve the constant and endpoint value while changing the polynomial.
            altered = coeffs.copy()
            altered[1] += 3
            altered[2] -= 2
            reject("monomial identity", fourth_power, m, altered, basis)


def endpoint_exponents(u, j, log_power, iterated, collision):
    power = 1-u
    check(power == 1+3*(u-F(1, 2)) == F(5, 8), "block exponent")
    check(-1-j == 3*j == -F(3, 4), "iterated log saving")
    check(power*log_power == 1 and power*iterated+3*j == 0, "threshold")
    check(power+3*j == -F(1, 8), "showcase")
    check(log_power*(F(1, 2)-u) == F(1, 5) < F(1, 4), "degree range")
    check(iterated*(F(1, 2)-u)-j == F(2, 5), "degree log factor")
    theta = F(6, 5)
    check(1+max(-theta/6, (1-theta)/2, 1-theta) == collision == F(9, 10),
          "cross-block collisions")


def shallow_exponents(graph_k, moment, layer, prime_power):
    r = F(1, 1)/(1+graph_k)
    check(r == layer == F(1, 8), "depth and class cutoffs")
    check(layer+prime_power == F(7, 8) < 1, "shallow weight per class")
    check(1-prime_power+1-r == moment*r == F(9, 8), "tail and small classes")
    theta = F(6, 5)
    check(max(F(1, 2)+theta*prime_power, 1+theta/4) == F(7, 5) < F(3, 2),
          "excess and lattice costs")
    check(F(3, 2)-theta/2 == F(9, 10) < 1, "Hall defect")


def strong_exponents(degree, sigma, u, cap_l, cap_j, threshold_l, threshold_j, global_j):
    # Exponents of L and J in m, then in the three decay exponents.
    check((cap_l, cap_j) < (F(1, 2), -F(1, 2)), "Thorner range for 4m")
    first = (1-cap_l, -cap_j)
    middle = (1-2*cap_l, -2*cap_j-1)
    last = ((1-cap_l)/2, -cap_j/2)
    check(first > (0, 1) and last > (0, 1) and middle == (0, 1),
          "two superlinear decays and one tunable multiple of J")
    check(2*cap_l-5 <= -4, "quadratic prefactor after exponential decay")
    check(degree == 3 and 1-sigma == F(31, 32), "identity-class error")
    q_power = threshold_l/2
    check(q_power == F(5, 4) and 2+degree*q_power == F(23, 4),
          "relative splitting error")
    tail = 1-(degree-1)*u
    angle = 1+3*(u-F(1, 2))
    check(tail == angle == F(2, 5), "balanced block powers")
    check((cap_l/(F(1, 2)-u), cap_j/(F(1, 2)-u)) == (F(5, 2), -5),
          "cap transition")
    check(threshold_l*tail == 1 and threshold_j*tail == -F(6, 5),
          "uncapped cost at endpoint")
    check((threshold_l-1-3*cap_l, threshold_j-3*cap_j) == (0, 0),
          "cap cost is order X at endpoint")
    check(threshold_j-F(1, 2)-global_j == F(1, 2), "global gain")
    check(global_j*tail < global_j-3*cap_j == -1, "one extra log-log factor")
    for eps in (F(1, 100), F(5, 4), F(249, 100), F(5, 2)):
        rate = tail*eps
        check(rate == 1-(threshold_l-eps)*tail <= 1, "fixed epsilon rate")
        check(1+3*cap_l-(threshold_l-eps) > rate, "cap term absorbs log powers")


def v4_exponents(shift, degree, angle, u, error, height, loglog, inflation, target):
    for m in (1, 2, 4, 17):
        check(F(m+1, 2)-m*shift == F(1, 2), "unitary center")
    check(height/2 == F(5, 4) and 2*2*2 < 3**2, "last block index bound")
    check(degree == angle == 3 and error == F(3, 4), "scalar and interval inputs")
    check(0 < error < 1 and error*height == F(15, 8), "summed angle error")
    check(2+degree*height/2 == F(23, 4), "relative square-root error log power")
    tail = 1-(degree-1)*u
    check(tail == 1+angle*(u-F(1, 2)) == F(2, 5), "index split")
    check((height*tail-1, loglog*tail) == (0, 0), "order X at equality")
    for eps in (0, F(1, 100), 1, F(249, 100), height, height+1):
        rate = 1-max(0, height-eps)*tail
        check(rate == min(1, eps*F(2, 5)), "R floor and fixed powers")
    for loss in (1, 3, 4):
        check((loglog-loss)*tail == -F(2*loss, 5), "log-log savings")
    check(inflation == F(1, 2) and target == -1, "inflation and global scale")
    check(loglog-inflation-target == F(1, 2), "divergent global ratio")
    check(F(6, 5)-F(1, 10)-1 == F(1, 10), "classical global gain")


def threshold_tests():
    # Model L and J as formal scale parameters. Choose perfect powers so
    # all boundary comparisons, including partial dyadic blocks, are exact.
    height = 2**25  # L^(5/2) at L = 2^10
    for y in (0, F(1, 2), 1, F(3, 2), 2, 3, height-1, height):
        r = max(1, y)
        blocks = [2**i for i in range(25) if 2**i < r]
        check((not blocks) == (y <= 1), "empty block range")
        if blocks:
            check(blocks[-1] < y <= 2*blocks[-1] <= 2*height, "partial last block")
        check((F(r, height)**2 == 1) == (y == height), "fifth power at boundary")
    # Squared ratios to H_j avoid approximating radicals. Alternate zero,
    # very small and slowly decreasing prescribed thresholds.
    for j in (4, 16, 256):
        for y in (F(0), F(1, j**2), F(1, j), F(1, isqrt(j))):
            raised2 = max(y, F(1, j))
            check(y*y < raised2 < 1 and raised2*j*j >= j, "inflated threshold")
            if y:
                check(raised2/(y*y) >= 1/y, "gain on positive thresholds")


def hall_test(graph, size):
    vertices = list(graph)
    defect = 0
    for mask in range(1 << len(vertices)):
        neighbors = {p for i, d in enumerate(vertices) if mask >> i & 1 for p in graph[d]}
        defect = max(defect, mask.bit_count()-len(neighbors))
    check(size+defect == len(vertices), "Hall deficiency")


def collision_exponents(theta, hall, weak, strong, total):
    check(theta == F(6, 5) < F(5, 4), "block cutoff and aggregate")
    check(hall == F(3, 2)-theta/2 == F(9, 10), "Hall power")
    terms = (-theta/6, (1-theta)/2, 1-theta)
    check(weak == max(terms) == -F(1, 10), "weak prime load")
    check(3*theta > 2 and strong == F(1, 3-1), "deep and large pairs")
    check(total == max(strong, 1+weak) == F(9, 10) < 1, "summable normalized loss")


def collision_test(choices, expected):
    # For a fixed outcome, compare all pairs with first-occurrence deletion.
    pairs = Counter()
    losses = Counter()
    seen = set()
    for i, (block, p) in enumerate(choices):
        for _, q in choices[:i]:
            if p == q:
                pairs[block] += 1
        if p in seen:
            losses[block] += 1
        seen.add(p)
    check(all(losses[b] <= pairs[b] for b in losses), "first occurrences")
    check((pairs, losses) == expected, "block collision counts")


def graph_boundaries():
    primes = (2, 3, 5)
    for bits in range(1 << 9):
        graph = {i: [p for j, p in enumerate(primes) if bits >> (3*i+j) & 1]
                 for i in range(3)}
        hall_test(graph, maximum_size(graph))
    reject("Hall", hall_test, {1: [2], 2: [2]}, 2)
    for y, size in [(0, 3), (2, 2), (3, 1), (5, 0), (6, 0)]:
        graph = {i: [p for p in primes if p > y] for i in range(3)}
        check(maximum_size(graph) == size, "strict threshold")
    triple = [(1, 5), (2, 5), (2, 5)]
    collision_test(triple, ({2: 3}, {2: 2}))
    reject("collisions", collision_test, triple, ({2: 2}, {2: 2}))
    # A point mass models a deterministic choice. The second distribution
    # models a weak choice of two edges with exact weights 1:2.
    strong = {5: F(1)}
    weak = {5: F(1, 3), 7: F(2, 3)}
    for earlier, later in product((strong, weak), repeat=2):
        for block in (1, 2):
            expectation = 0
            for p, q in product(earlier, later):
                hits = {block: 1} if p == q else {}
                collision_test([(1, p), (block, q)], (hits, hits))
                expectation += earlier[p]*later[q]*(p == q)
            check(expectation == sum(w*later.get(p, 0) for p, w in earlier.items()),
                  "ordered independent choices")


def main():
    polys = {D: hilbert(D) for D in range(-3, -72, -1) if fundamental(D)}
    check(len(polys) == 24 and {len(H)-1 for H in polys.values()} ==
          {1, 2, 3, 4, 5, 7}, "class numbers")
    check(polys[-3] == [1, 0] and polys[-4] == [1, -1728] and
          polys[-15] == [1, 191025, -121287375], "known values")
    reject("numerator", certify_value, polys[-15], 1, 2, 2*numerator(polys[-15], 1, 2))
    reject("reduction", trace, 13, 7, 7)
    reject("reduction", trace, 5, 6, 5)
    reject("reduction", trace, 1000, 1, 13)
    check(not maximum_size({}) and not maximum_size({1: []}), "empty graphs")
    primes = list(primes_to(200000))
    sizes = [graph_tests(polys, primes, a, b) for a, b in CENTERS]
    check([x for x, _ in sizes] == [14, 24, 17, 21, 24], "tested-prime maxima")
    check([y for _, y in sizes] == [23, 24, 24, 24, 24], "full maxima")
    for p, d, r in [(5, 3, 1), (7, 11, 2), (11, 3, 1)]:
        quaternion(p, d, r)
    ramified(polys, primes, quaternion(13, 7, 1))
    for i in range(301):
        t = F(i, 150)
        check(feasible(t) == (1 < t < F(4, 3)), "cutoff window")
    balance(F(6, 5))
    for t in [F(1), F(4, 3), F(5, 4)]:
        reject("balance", balance, t)
    torsion_tests()
    chebyshev_tests()
    classical = [F(3, 8), -F(1, 4), F(8, 5), F(6, 5), F(9, 10)]
    strong = [3, F(1, 32), F(3, 10), F(1, 2), -1, F(5, 2), -3, -4]
    v4 = [F(1, 2), 3, 3, F(3, 10), F(3, 4), F(5, 2), 0, F(1, 2), -1]
    collision = [F(6, 5), F(9, 10), -F(1, 10), F(1, 2), F(9, 10)]
    threshold_tests()
    graph_boundaries()
    shallow = [7, 9, F(1, 8), F(3, 4)]
    for test, exponents in [(endpoint_exponents, classical), (shallow_exponents, shallow),
                            (strong_exponents, strong), (v4_exponents, v4),
                            (collision_exponents, collision)]:
        test(*exponents)
        for i in range(len(exponents)):
            altered = exponents.copy()
            altered[i] += F(1, 100)
            reject(test.__name__, test, *altered)
    print("Rejected: " + ", ".join(f"{k}={v}" for k, v in mutations.items()))
    print(f"PASS: {checks} assertions, {mutations.total()} mutations rejected")


if __name__ == "__main__":
    main()

"""Finite certificates using outward-rounded integer intervals."""
from fractions import Fraction as F
from itertools import product
from math import gcd, isqrt

checks = mutations = 0


def check(condition, reason):
    global checks
    if not condition:
        raise AssertionError(reason)
    checks += 1


def reject(test, *args):
    global mutations
    try:
        test(*args)
    except AssertionError:
        mutations += 1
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
    for k in range(100):
        t += integer((-1)**k) / ((2*k+1)*n**(2*k+1))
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
    for n in range(96, 0, -1):
        a, b = mul(v, z)
        v = add(ONE, (a/n, b/n))
    v = add(v, (I(-1, 1),)*2)  # 2/97! < 1/S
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


def singular(N, A, B):
    t = isqrt(N*S*S)
    w = (PI*I(t, t+1)/(64*A), PI*integer(B)/(64*A))
    inv = exponential(w)
    q = exponential(tuple(-x for x in w))
    value = ZERO
    for a in reversed(J):
        value = add(mul(value, q), (integer(a), integer(0)))
    # |qj| < 10^10 on |q|=1/10, |q|<1/200 at reduced forms.
    tail = 1 + 2*10**10*S//20**121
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


CENTERS = [(1, 2), (5, 6), (13, 7), (1000, 1)]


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
            if p > 200000 or not good(a, b, p):
                continue
            t = trace(a, b, p)
            if not t:
                continue
            v = isqrt((4*p-t*t)//(-D))
            ordinary(D, p, t, v)
            reject(ordinary, -D, p, t, v)
            check(owners.setdefault(p, D) == D, "two ordinary owners")
        residual[D] = value
    check(len(set(owners.values())) >= 2, "distinct ordinary CM fields")
    explicit = matching(graph)
    if (a, b) in [(5, 6), (44, 1)]:
        check(len(explicit) == len(polys), "explicit saturation")
    # All remaining prime vertices are private leaves. Collapse each
    # nonempty group to the symbol for its least prime divisor.
    for D, u in residual.items():
        check(all(gcd(u, v) == 1 for E, v in residual.items() if E != D),
              "private residual primes")
        if u > 1:
            graph[D].append(("least", u))
    owner = matching(graph)
    # A vertex cover of equal size certifies optimality after compression.
    left = set(graph)-set(owner.values())
    while True:
        right = {p for D in left for p in graph[D]}
        reach = {D for p, D in owner.items() if p in right}
        if reach <= left:
            break
        left |= reach
    check(len(graph)-len(left)+len(right) == len(owner), "vertex cover")
    check(len(owner) == len(polys) - (a == 1 and b == 2), "full graph size")
    print(f"j={a}/{b}: {len(owners)} ordinary primes, "
          f"{len(explicit)} explicit, full maximum {len(owner)}/{len(polys)}")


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
    s, t = (d+1)//4, (r*r+p)//d
    gram = [[2, 1, 0, r], [1, 1-2*s, r, r],
            [0, r, -2*t, -t], [r, r, -t, r*r-2*s*t]]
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
                    if n % p**(2*m):
                        tight = True
                        reject(divisible, n, p, 2*m)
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
                shift = [0]
                for a in H:
                    shift = [x*j+y for x, y in zip(shift+[0], [a]+shift)]
                m = next(i for i, c in enumerate(shift) if c % p)
                check(m % 2 == 0 and shift[0] % p**(m//2+1) != 0 and
                      all(c % p**((m-i+1)//2) == 0
                          for i, c in enumerate(shift[:m])), "slope -1/2")
                # A two-root disc suffices by itself. For the four-root
                # disc enumerate the directions in the unique order type.
                n = len(at13(-D)) if p == 13 else 1
                multiplicity(m, n)
                if m > 2:
                    check((D, p, j, n) == (-39, 13, 5, 2), "four-root disc")
                    reject(multiplicity, m, 1)
                cases += 1
    check(cases == 12, "ramified coverage")
    print(f"{cases} nonelliptic ramified discs, including four roots at p=13")


def feasible(t):
    return (1-t/2 < F(1, 2) and F(1, 2)+3*t/4 < F(3, 2)
            and 1+t/4 < F(3, 2))


def balance(t):
    check(feasible(t) and 3*t/4 == F(3, 2)-t/2 == F(9, 10), "balance")


def main():
    polys = {D: hilbert(D) for D in range(-3, -72, -1) if fundamental(D)}
    check(len(polys) == 24 and {len(H)-1 for H in polys.values()} ==
          {1, 2, 3, 4, 5, 7}, "class numbers")
    check(polys[-3] == [1, 0] and polys[-4] == [1, -1728] and
          polys[-15] == [1, 191025, -121287375], "known values")
    reject(certify_value, polys[-15], 1, 2, 2*numerator(polys[-15], 1, 2))
    reject(trace, 13, 7, 7)
    reject(trace, 5, 6, 5)
    reject(trace, 1000, 1, 13)
    check(not matching({}) and not matching({1: []}), "empty graphs")
    primes = list(primes_to(200000))
    for a, b in CENTERS+[(44, 1)]:
        graph_tests(polys, primes, a, b)
    for p, d, r in [(5, 3, 1), (7, 11, 2), (11, 3, 1)]:
        quaternion(p, d, r)
    ramified(polys, primes, quaternion(13, 7, 1))
    for i in range(301):
        t = F(i, 150)
        check(feasible(t) == (1 < t < F(4, 3)), "cutoff window")
    balance(F(6, 5))
    for t in [F(1), F(4, 3), F(5, 4)]:
        reject(balance, t)
    print(f"PASS: {checks} assertions, {mutations} mutations rejected")


if __name__ == "__main__":
    main()

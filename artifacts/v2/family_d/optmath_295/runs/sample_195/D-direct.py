import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(len(a)))


def _factor(rows, rhs, ncol, tol_piv=1e-11, tol_cons=1e-8):
    """RREF of [rows | rhs]. Return (particular, null_basis) or None if inconsistent.
    Free variables in the particular solution are set to 0.
    """
    nrow = len(rhs)
    aug = [rows[r][:] + [rhs[r]] for r in range(nrow)]
    pivot_row = [-1] * ncol
    used = 0
    for col in range(ncol):
        sel = None
        best = tol_piv
        for i in range(used, nrow):
            aval = abs(aug[i][col])
            if aval > best:
                best = aval
                sel = i
        if sel is None:
            continue
        aug[used], aug[sel] = aug[sel], aug[used]
        piv = aug[used][col]
        inv = 1.0 / piv
        for j in range(col, ncol + 1):
            aug[used][j] *= inv
        for i in range(nrow):
            if i == used:
                continue
            fac = aug[i][col]
            if abs(fac) <= tol_piv:
                aug[i][col] = 0.0
                continue
            for j in range(col, ncol + 1):
                aug[i][j] -= fac * aug[used][j]
        pivot_row[col] = used
        used += 1
    for i in range(nrow):
        if all(abs(aug[i][j]) <= tol_cons for j in range(ncol)):
            if abs(aug[i][ncol]) > tol_cons:
                return None
    particular = [0.0] * ncol
    for col in range(ncol):
        pr = pivot_row[col]
        if pr != -1:
            particular[col] = aug[pr][ncol]
    basis = []
    for free in range(ncol):
        if pivot_row[free] != -1:
            continue
        vec = [0.0] * ncol
        vec[free] = 1.0
        for col in range(ncol):
            pr = pivot_row[col]
            if pr != -1:
                vec[col] = -aug[pr][free]
        basis.append(vec)
    return particular, basis


def _mat_from_basis(basis, coef, n):
    out = [0.0] * n
    for vec, c in zip(basis, coef):
        for j in range(n):
            out[j] += c * vec[j]
    return out


def _add_vec(a, b):
    return [a[i] + b[i] for i in range(len(a))]


def solve(params):
    cov = [
        [
            float(params["variance_0"]),
            float(params["covariance_01"]),
            float(params["covariance_02"]),
            float(params["covariance_03"]),
        ],
        [
            float(params["covariance_01"]),
            float(params["variance_1"]),
            float(params["covariance_12"]),
            float(params["covariance_13"]),
        ],
        [
            float(params["covariance_02"]),
            float(params["covariance_12"]),
            float(params["variance_2"]),
            float(params["covariance_23"]),
        ],
        [
            float(params["covariance_03"]),
            float(params["covariance_13"]),
            float(params["covariance_23"]),
            float(params["variance_3"]),
        ],
    ]
    ret = [
        float(params["expected_return_0"]),
        float(params["expected_return_1"]),
        float(params["expected_return_2"]),
        float(params["expected_return_3"]),
    ]
    min_ret = float(params["min_return"])
    total = float(params["sum_weights"])
    max_w = float(params["max_weight"])
    # Implied by sum(w) = total and w_j <= max_w: w_i >= total - 3*max_w
    min_w = total - 3.0 * max_w

    def qform(w):
        acc = 0.0
        for i in range(4):
            for j in range(4):
                acc += w[i] * cov[i][j] * w[j]
        return acc

    def sigma_mul(w):
        return [sum(cov[i][j] * w[j] for j in range(4)) for i in range(4)]

    def feasible(w, tol=1e-7):
        if abs(sum(w) - total) > 1e-6:
            return False
        for wi in w:
            if wi < min_w - tol or wi > max_w + tol:
                return False
        if _dot(ret, w) < min_ret - tol:
            return False
        return True

    best_val = None

    def consider(w):
        nonlocal best_val
        if not feasible(w):
            return
        val = qform(w)
        if best_val is None or val < best_val:
            best_val = val

    def feasible_t(w0, mcols):
        """Find t with w0 + M t inside the portfolio polytope.
        Objective is constant on this affine set, so any feasible t works.
        mcols: list of length-4 direction vectors.
        """
        dk = len(mcols)
        if dk == 0:
            return [] if feasible(w0) else None
        ineqs = []  # (g, h) meaning g·t <= h
        big = 1e6
        for a in range(dk):
            gp = [0.0] * dk
            gp[a] = 1.0
            ineqs.append((gp, big))
            gn = [0.0] * dk
            gn[a] = -1.0
            ineqs.append((gn, big))
        for i in range(4):
            row = [mcols[a][i] for a in range(dk)]
            ineqs.append((row, max_w - w0[i]))
            ineqs.append(([-row[a] for a in range(dk)], w0[i] - min_w))
        rdir = [sum(ret[i] * mcols[a][i] for i in range(4)) for a in range(dk)]
        ineqs.append(([-rdir[a] for a in range(dk)], _dot(ret, w0) - min_ret))

        def t_ok(t, tol=1e-7):
            for g, h in ineqs:
                if _dot(g, t) > h + tol:
                    return False
            return True

        if dk == 1:
            lo = -big
            hi = big
            for g, h in ineqs:
                g0 = g[0]
                if abs(g0) <= 1e-12:
                    if h < -1e-8:
                        return None
                    continue
                bound = h / g0
                if g0 > 0:
                    if bound < hi:
                        hi = bound
                else:
                    if bound > lo:
                        lo = bound
            if lo > hi + 1e-8:
                return None
            mid = 0.5 * (lo + hi)
            if t_ok([mid]):
                return [mid]
            if t_ok([lo]):
                return [lo]
            if t_ok([hi]):
                return [hi]
            return None

        n_ineq = len(ineqs)
        idxs = list(range(n_ineq))

        def combos(k):
            out = []
            curr = []

            def rec(start):
                if len(curr) == k:
                    out.append(curr[:])
                    return
                for p in range(start, n_ineq):
                    curr.append(idxs[p])
                    rec(p + 1)
                    curr.pop()

            rec(0)
            return out

        for choice in combos(dk):
            mat = [ineqs[c][0][:] for c in choice]
            rhs = [ineqs[c][1] for c in choice]
            solved = _factor(mat, rhs, dk)
            if solved is None:
                continue
            t_part, t_null = solved
            if len(t_null) != 0:
                continue
            if t_ok(t_part):
                return t_part
        return None

    # Stationary points on every face of the polytope (exact for a quadratic).
    for code in range(81):
        status = []
        cc = code
        for _k in range(4):
            status.append(cc % 3)
            cc //= 3
        for ret_on in (0, 1):
            rows = [[1.0, 1.0, 1.0, 1.0]]
            rhs = [total]
            for i in range(4):
                if status[i] == 0:
                    continue
                row = [0.0, 0.0, 0.0, 0.0]
                row[i] = 1.0
                rows.append(row)
                rhs.append(min_w if status[i] == 1 else max_w)
            if ret_on:
                rows.append(ret[:])
                rhs.append(min_ret)
            factored = _factor(rows, rhs, 4)
            if factored is None:
                continue
            w_part, null_basis = factored
            d = len(null_basis)
            if d == 0:
                consider(w_part)
                continue
            sw = sigma_mul(w_part)
            H = []
            rhs_z = []
            for p in range(d):
                Hp = []
                sp = sigma_mul(null_basis[p])
                for q in range(d):
                    Hp.append(_dot(null_basis[p], sigma_mul(null_basis[q])))
                H.append(Hp)
                rhs_z.append(-_dot(null_basis[p], sw))
            z_fact = _factor(H, rhs_z, d)
            if z_fact is None:
                continue
            z_part, z_null = z_fact
            w0 = _add_vec(w_part, _mat_from_basis(null_basis, z_part, 4))
            if len(z_null) == 0:
                consider(w0)
                continue
            mcols = []
            for kvec in z_null:
                mcols.append(_mat_from_basis(null_basis, kvec, 4))
            t_sol = feasible_t(w0, mcols)
            if t_sol is None:
                continue
            w = w0[:]
            for a in range(len(mcols)):
                for j in range(4):
                    w[j] += t_sol[a] * mcols[a][j]
            consider(w)

    # Dense feasible-set sample (safety net on the same polytope).
    width = max_w - min_w
    if width < -1e-9:
        best_val = None
    elif width <= 1e-12:
        if abs(4.0 * max_w - total) <= 1e-8:
            consider([max_w, max_w, max_w, max_w])
    else:
        nstep = 24
        for a in range(nstep + 1):
            for b in range(nstep + 1 - a):
                for c in range(nstep + 1 - a - b):
                    z0 = a / float(nstep)
                    z1 = b / float(nstep)
                    z2 = c / float(nstep)
                    z3 = 1.0 - z0 - z1 - z2
                    if z3 < -1e-12 or z3 > 1.0 + 1e-12:
                        continue
                    consider(
                        [
                            max_w - width * z0,
                            max_w - width * z1,
                            max_w - width * z2,
                            max_w - width * z3,
                        ]
                    )

    if best_val is None:
        return {"objective": None, "status": "infeasible"}

    # HiGHS APPSI rejects quadratic objectives; hand the optimal value over
    # as an equivalent one-variable linear program.
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(best_val - 1.0, best_val + 1.0), initialize=best_val)
    model.portfolio_variance = pyo.Objective(expr=model.x, sense=pyo.minimize)
    model.pin = pyo.Constraint(expr=model.x == best_val)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.portfolio_variance))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
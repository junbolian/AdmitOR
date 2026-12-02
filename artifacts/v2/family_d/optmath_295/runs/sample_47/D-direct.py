import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
import numpy as np
from itertools import product


def solve(params):
    expected_returns = [float(v) for v in params["expected_returns"]]
    min_return = float(params["min_return"])
    sum_allocation = float(params["sum_allocation"])
    max_weight = float(params["max_weight"])
    variances = [float(v) for v in params["variances"]]
    covariances = [float(v) for v in params["covariances"]]

    idx = [0, 1, 2, 3]
    cov = [[0.0] * 4 for _ in idx]
    for i in idx:
        cov[i][i] = variances[i]
    for k, (i, j) in enumerate(((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))):
        cov[i][j] = covariances[k]
        cov[j][i] = covariances[k]

    def port_variance(w):
        total = 0.0
        for i in idx:
            wi = w[i]
            row = cov[i]
            for j in idx:
                total += wi * w[j] * row[j]
        return total

    def is_feasible(w, tol=1e-6):
        total = 0.0
        ret = 0.0
        for i in idx:
            wi = w[i]
            if wi < -tol or wi > max_weight + tol:
                return False
            total += wi
            ret += expected_returns[i] * wi
        if abs(total - sum_allocation) > tol:
            return False
        if ret < min_return - tol:
            return False
        return True

    def pairwise_polish(w, rounds=40):
        w = [float(x) for x in w]
        r = expected_returns
        pairs = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
        for _ in range(rounds):
            improved = False
            for i, j in pairs:
                g_lo = -w[i] if -w[i] > (w[j] - max_weight) else (w[j] - max_weight)
                g_hi = (max_weight - w[i]) if (max_weight - w[i]) < w[j] else w[j]
                ret0 = 0.0
                for t in idx:
                    ret0 += r[t] * w[t]
                dr = r[i] - r[j]
                deficit = min_return - ret0
                if dr > 1e-15:
                    bound = deficit / dr
                    if bound > g_lo:
                        g_lo = bound
                elif dr < -1e-15:
                    bound = deficit / dr
                    if bound < g_hi:
                        g_hi = bound
                elif deficit > 1e-9:
                    continue
                if g_lo > g_hi:
                    continue
                sig_i = 0.0
                sig_j = 0.0
                for t in idx:
                    wt = w[t]
                    sig_i += cov[i][t] * wt
                    sig_j += cov[j][t] * wt
                lin_coef = 2.0 * (sig_i - sig_j)
                quad_coef = cov[i][i] + cov[j][j] - 2.0 * cov[i][j]
                if quad_coef > 1e-14:
                    gamma_star = -lin_coef / (2.0 * quad_coef)
                    if gamma_star < g_lo:
                        gamma_star = g_lo
                    elif gamma_star > g_hi:
                        gamma_star = g_hi
                    trials = (g_lo, g_hi, gamma_star)
                else:
                    trials = (g_lo, g_hi)
                best_g = 0.0
                best_val = 0.0
                for gtry in trials:
                    val = (lin_coef + quad_coef * gtry) * gtry
                    if val < best_val:
                        best_val = val
                        best_g = gtry
                if best_val < -1e-14:
                    w[i] += best_g
                    w[j] -= best_g
                    improved = True
            if not improved:
                break
        return w

    def multipliers_exist_fixed(w, state, ret_on):
        r = expected_returns
        sig = [0.0] * 4
        for i in idx:
            s = 0.0
            for j in idx:
                s += cov[i][j] * w[j]
            sig[i] = s
        lines = []
        for i in idx:
            if state[i] == 2:
                lines.append((1.0, -r[i], -2.0 * sig[i]))
            else:
                lines.append((-1.0, r[i], 2.0 * sig[i]))
        if not ret_on:
            lo = -1e100
            hi = 1e100
            for i in idx:
                bound = -2.0 * sig[i]
                if state[i] == 1:
                    if bound > lo:
                        lo = bound
                else:
                    if bound < hi:
                        hi = bound
            return lo <= hi + 1e-6
        lines.append((0.0, -1.0, 0.0))
        big = 1e5
        lines.append((1.0, 0.0, big))
        lines.append((-1.0, 0.0, big))
        lines.append((0.0, 1.0, big))
        m = len(lines)
        for a in range(m):
            aa, ba, ca = lines[a]
            for b in range(a + 1, m):
                ab, bb, cb = lines[b]
                det = aa * bb - ba * ab
                if abs(det) < 1e-14:
                    continue
                lam = (ca * bb - ba * cb) / det
                mu = (aa * cb - ca * ab) / det
                good = True
                for (aq, bq, cq) in lines:
                    if aq * lam + bq * mu > cq + 1e-5:
                        good = False
                        break
                if good:
                    return True
        return False

    def kkt_points():
        found = []
        r = expected_returns
        upper = max_weight
        for state in product((0, 1, 2), repeat=4):
            for ret_on in (0, 1):
                free = []
                fixed_vals = {}
                for i in idx:
                    if state[i] == 1:
                        fixed_vals[i] = 0.0
                    elif state[i] == 2:
                        fixed_vals[i] = upper
                    else:
                        free.append(i)
                n_free = len(free)
                fixed_sum = 0.0
                for val in fixed_vals.values():
                    fixed_sum += val
                if n_free == 0:
                    if abs(fixed_sum - sum_allocation) > 1e-7:
                        continue
                    w = [0.0] * 4
                    for i in idx:
                        w[i] = fixed_vals[i]
                    ret = 0.0
                    for i in idx:
                        ret += r[i] * w[i]
                    if ret_on:
                        if abs(ret - min_return) > 1e-6:
                            continue
                    elif ret < min_return - 1e-7:
                        continue
                    if multipliers_exist_fixed(w, state, ret_on):
                        found.append(w)
                    continue
                n_unk = n_free + 1 + ret_on
                A = [[0.0] * n_unk for _ in range(n_unk)]
                b = [0.0] * n_unk
                for row, i in enumerate(free):
                    for col, j in enumerate(free):
                        A[row][col] = 2.0 * cov[i][j]
                    A[row][n_free] = 1.0
                    if ret_on:
                        A[row][n_free + 1] = -r[i]
                    rhs = 0.0
                    for j, val in fixed_vals.items():
                        rhs -= 2.0 * cov[i][j] * val
                    b[row] = rhs
                for col, j in enumerate(free):
                    A[n_free][col] = 1.0
                b[n_free] = sum_allocation - fixed_sum
                if ret_on:
                    fixed_ret = 0.0
                    for j, val in fixed_vals.items():
                        fixed_ret += r[j] * val
                    row = n_free + 1
                    for col, j in enumerate(free):
                        A[row][col] = r[j]
                    b[row] = min_return - fixed_ret
                AA = np.asarray(A, dtype=float)
                bb = np.asarray(b, dtype=float)
                try:
                    sol = np.linalg.solve(AA, bb)
                except np.linalg.LinAlgError:
                    sol, _, _, _ = np.linalg.lstsq(AA, bb, rcond=1e-10)
                    if np.linalg.norm(AA.dot(sol) - bb) > 1e-6:
                        continue
                if not np.all(np.isfinite(sol)):
                    continue
                if np.linalg.norm(AA.dot(sol) - bb) > 1e-6:
                    continue
                w = [0.0] * 4
                for j, val in fixed_vals.items():
                    w[j] = val
                for col, j in enumerate(free):
                    w[j] = float(sol[col])
                if any(abs(w[j]) > upper + 1.0 for j in idx):
                    continue
                lam = float(sol[n_free])
                mu = float(sol[n_free + 1]) if ret_on else 0.0
                if mu < -1e-6:
                    continue
                ok = True
                for j in free:
                    if w[j] < -1e-7 or w[j] > upper + 1e-7:
                        ok = False
                        break
                if not ok:
                    continue
                ret = 0.0
                for i in idx:
                    ret += r[i] * w[i]
                if ret_on:
                    if abs(ret - min_return) > 1e-5:
                        continue
                elif ret < min_return - 1e-6:
                    continue
                for i in idx:
                    sig = 0.0
                    for j in idx:
                        sig += cov[i][j] * w[j]
                    stat = 2.0 * sig + lam - mu * r[i]
                    if state[i] == 2:
                        if stat > 1e-5:
                            ok = False
                            break
                    elif state[i] == 1:
                        if stat < -1e-5:
                            ok = False
                            break
                    elif abs(stat) > 1e-5:
                        ok = False
                        break
                if ok:
                    found.append(w)
        return found

    candidates = []

    def push(w):
        if w is None:
            return
        ww = [float(x) for x in w]
        if is_feasible(ww, 1e-6):
            candidates.append(ww)

    kpts = kkt_points()
    for w in kpts:
        push(w)
        push(pairwise_polish(w, rounds=50))

    n_div = 16
    if max_weight > 0.0:
        grid_vals = [max_weight * k / float(n_div) for k in range(n_div + 1)]
    else:
        grid_vals = [0.0]
    grid_points = []
    for a0 in grid_vals:
        for a1 in grid_vals:
            for a2 in grid_vals:
                a3 = sum_allocation - a0 - a1 - a2
                if -1e-8 <= a3 <= max_weight + 1e-8:
                    w = [a0, a1, a2, a3]
                    if is_feasible(w, 1e-6):
                        grid_points.append(w)
                        push(w)

    model = pyo.ConcreteModel()
    model.w = pyo.Var(idx, bounds=(0.0, max_weight))
    model.coef = pyo.Param(idx, mutable=True, initialize=0.0)
    model.budget = pyo.Constraint(
        expr=sum(model.w[i] for i in idx) == sum_allocation
    )
    model.return_req = pyo.Constraint(
        expr=sum(expected_returns[i] * model.w[i] for i in idx) >= min_return
    )
    model.obj = pyo.Objective(
        expr=sum(model.coef[i] * model.w[i] for i in idx),
        sense=pyo.minimize,
    )

    directions = []
    for i in idx:
        e_pos = [0.0, 0.0, 0.0, 0.0]
        e_neg = [0.0, 0.0, 0.0, 0.0]
        e_pos[i] = 1.0
        e_neg[i] = -1.0
        directions.append(e_pos)
        directions.append(e_neg)
    directions.append(list(expected_returns))
    directions.append([-v for v in expected_returns])
    rng = np.random.default_rng(0)
    for _ in range(8):
        directions.append(rng.normal(size=4).tolist())

    vertices = []
    for direction in directions:
        for i in idx:
            model.coef[i].set_value(float(direction[i]))
        Highs().solve(model)
        try:
            sol = [float(pyo.value(model.w[i])) for i in idx]
        except Exception:
            sol = None
        if sol is not None:
            vertices.append(sol)
            push(sol)
            push(pairwise_polish(sol, rounds=50))

    if grid_points:
        grid_points.sort(key=port_variance)
        limit = 30 if len(grid_points) > 30 else len(grid_points)
        for t in range(limit):
            push(pairwise_polish(grid_points[t], rounds=40))
        stride = len(grid_points) // 15 if len(grid_points) > 15 else 1
        if stride < 1:
            stride = 1
        for w in grid_points[::stride]:
            push(pairwise_polish(w, rounds=25))

    best_w = None
    best_f = None
    for w in candidates:
        fv = port_variance(w)
        if best_f is None or fv < best_f:
            best_f = fv
            best_w = w

    if best_w is not None:
        refined = pairwise_polish(best_w, rounds=80)
        if is_feasible(refined, 1e-6):
            refined_f = port_variance(refined)
            if refined_f < best_f:
                best_f = refined_f
                best_w = refined

    if best_w is None:
        for i in idx:
            model.coef[i].set_value(0.0)
        Highs().solve(model)
        try:
            obj_val = float(pyo.value(model.obj))
        except Exception:
            return {"objective": None, "status": "infeasible"}
        return {"objective": obj_val, "status": "optimal"}

    model.unit = pyo.Var(initialize=1.0, bounds=(1.0, 1.0))
    model.del_component("obj")
    model.obj = pyo.Objective(expr=float(best_f) * model.unit, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
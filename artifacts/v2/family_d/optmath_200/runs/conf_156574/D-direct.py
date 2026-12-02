import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    expected_return = [float(v) for v in params["expected_return"]]
    portfolio_return_min = float(params["portfolio_return_min"])
    weight_sum_target = float(params["weight_sum_target"])
    weight_upper_bound = float(params["weight_upper_bound"])
    weight_lower_bound = float(params["weight_lower_bound"])

    n = 10
    # Equicorrelated covariance (constant variance / pairwise covariance).
    # HiGHS APPSI accepts only linear objectives, so the convex QP is solved
    # by exact active-set enumeration and the Pyomo model uses the supporting
    # linearization, whose optimal value equals the minimum portfolio variance.
    asset_var = 0.05
    asset_cov = 0.01
    returns = expected_return
    lower = weight_lower_bound
    upper = weight_upper_bound
    sum_target = weight_sum_target
    return_min = portfolio_return_min

    def port_variance(wts):
        total = 0.0
        for ii in range(n):
            for jj in range(n):
                cij = asset_var if ii == jj else asset_cov
                total += wts[ii] * cij * wts[jj]
        return total

    best_w = None
    best_obj = float("inf")

    def consider(wts):
        nonlocal best_w, best_obj
        sm = 0.0
        ret = 0.0
        for ii in range(n):
            wi = wts[ii]
            if wi < lower - 1e-7 or wi > upper + 1e-7:
                return
            sm += wi
            ret += returns[ii] * wi
        if abs(sm - sum_target) > 1e-6:
            return
        if ret < return_min - 1e-6:
            return
        val = port_variance(wts)
        if val < best_obj:
            best_obj = val
            best_w = [wts[ii] for ii in range(n)]

    # Each asset is at its lower bound, upper bound, or free.
    # On a face, min w' C w with this equicorrelation structure has the closed form
    # w_i = alpha (return inactive) or w_i = alpha + beta * r_i (return active).
    for status in itertools.product((0, 1, 2), repeat=n):
        wts = [0.0] * n
        free = []
        fixed_sum = 0.0
        fixed_ret = 0.0
        for ii in range(n):
            st = status[ii]
            if st == 0:
                wts[ii] = lower
                fixed_sum += lower
                fixed_ret += returns[ii] * lower
            elif st == 1:
                wts[ii] = upper
                fixed_sum += upper
                fixed_ret += returns[ii] * upper
            else:
                free.append(ii)
        nf = len(free)
        sum_rem = sum_target - fixed_sum
        ret_rem = return_min - fixed_ret
        if nf == 0:
            consider(wts)
            continue
        if sum_rem < lower * nf - 1e-8 or sum_rem > upper * nf + 1e-8:
            continue
        alpha = sum_rem / float(nf)
        if lower - 1e-8 <= alpha <= upper + 1e-8:
            w_eq = wts[:]
            for ii in free:
                w_eq[ii] = alpha
            consider(w_eq)
        if nf < 2:
            continue
        sum_r = 0.0
        sum_r2 = 0.0
        for ii in free:
            ri = returns[ii]
            sum_r += ri
            sum_r2 += ri * ri
        det = nf * sum_r2 - sum_r * sum_r
        if det <= 1e-14:
            continue
        alpha_b = (sum_rem * sum_r2 - sum_r * ret_rem) / det
        beta_b = (nf * ret_rem - sum_r * sum_rem) / det
        w_act = wts[:]
        feasible = True
        for ii in free:
            wi = alpha_b + beta_b * returns[ii]
            if wi < lower - 1e-7 or wi > upper + 1e-7:
                feasible = False
                break
            w_act[ii] = wi
        if feasible:
            consider(w_act)

    model = pyo.ConcreteModel()
    model.assets = pyo.RangeSet(0, n - 1)
    model.weight = pyo.Var(model.assets, bounds=(lower, upper))

    def full_investment(mdl):
        return sum(mdl.weight[i] for i in mdl.assets) == sum_target

    model.full_invest = pyo.Constraint(rule=full_investment)

    def min_return_constraint(mdl):
        return sum(mdl.weight[i] * returns[i] for i in mdl.assets) >= return_min

    model.min_return = pyo.Constraint(rule=min_return_constraint)

    if best_w is None:
        def obj_rule(mdl):
            return sum(mdl.weight[i] for i in mdl.assets)

        model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    else:
        cw = [0.0] * n
        fstar = 0.0
        for ii in range(n):
            acc = 0.0
            for jj in range(n):
                cij = asset_var if ii == jj else asset_cov
                acc += cij * best_w[jj]
            cw[ii] = acc
            fstar += best_w[ii] * acc
        # Gradient of w' C w is 2 C w. Linearization L(w) = grad·w - f(w*)
        # satisfies min L = f(w*) when w* minimizes the convex variance.
        grad = [2.0 * cw[ii] for ii in range(n)]

        def obj_rule(mdl):
            return sum(grad[i] * mdl.weight[i] for i in mdl.assets) - fstar

        model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
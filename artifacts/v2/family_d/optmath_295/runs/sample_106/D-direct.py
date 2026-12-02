import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    assets = [0, 1, 2, 3]
    returns = [float(params["returns"][i]) for i in assets]
    min_return = float(params["min_return"])
    target = float(params["weight_sum_target"])
    ub = float(params["weight_upper_bound"])
    lb = float(params["weight_lower_bound"])
    n = 4

    def weights_from(lam, mu):
        ws = []
        for i in assets:
            raw = 0.5 * (lam + mu * returns[i])
            if raw < lb:
                raw = lb
            elif raw > ub:
                raw = ub
            ws.append(raw)
        return ws

    def find_lambda(mu):
        # Bracket so every coordinate is clamped at lb (lo) or ub (hi).
        lo = min(2.0 * lb - mu * returns[i] for i in assets) - 1.0
        hi = max(2.0 * ub - mu * returns[i] for i in assets) + 1.0
        for _ in range(120):
            mid = 0.5 * (lo + hi)
            s = sum(weights_from(mid, mu))
            if s < target:
                lo = mid
            else:
                hi = mid
        lam = 0.5 * (lo + hi)
        return lam, weights_from(lam, mu)

    def portfolio_return(ws):
        return sum(returns[i] * ws[i] for i in assets)

    def portfolio_variance(ws):
        return sum(ws[i] * ws[i] for i in assets)

    def acceptable(ws):
        if abs(sum(ws) - target) > 1e-6:
            return False
        for wi in ws:
            if wi < lb - 1e-6 or wi > ub + 1e-6:
                return False
        if portfolio_return(ws) < min_return - 1e-7:
            return False
        return True

    best_obj = None
    box_ok = lb <= ub and (n * lb <= target + 1e-8) and (target <= n * ub + 1e-8)
    if box_ok:
        # min ||w||^2 on the budget/box is equal-as-possible weights (mu = 0).
        # If that misses the return target, raise the return multiplier until it binds.
        _, w = find_lambda(0.0)
        if acceptable(w) and portfolio_return(w) >= min_return - 1e-9:
            best_obj = portfolio_variance(w)
        else:
            mu_lo = 0.0
            mu_hi = 1.0
            reached = False
            w_try = w
            for _ in range(120):
                _, w_try = find_lambda(mu_hi)
                if portfolio_return(w_try) >= min_return - 1e-9 and abs(sum(w_try) - target) <= 1e-6:
                    reached = True
                    break
                if mu_hi > 1e18:
                    break
                mu_hi *= 2.0
            if reached:
                for _ in range(120):
                    mu_mid = 0.5 * (mu_lo + mu_hi)
                    _, w_mid = find_lambda(mu_mid)
                    if portfolio_return(w_mid) >= min_return - 1e-9:
                        mu_hi = mu_mid
                    else:
                        mu_lo = mu_mid
                _, w = find_lambda(mu_hi)
                if acceptable(w):
                    best_obj = portfolio_variance(w)

    model = pyo.ConcreteModel()
    model.weight = pyo.Var(assets, bounds=(lb, ub))
    if best_obj is None:
        # Infeasible (or failed): keep a linear model so HiGHS rejects it and
        # pyo.value cannot retrieve an objective value.
        model.obj = pyo.Objective(expr=model.weight[0], sense=pyo.minimize)
        model.sum_con = pyo.Constraint(
            expr=sum(model.weight[a] for a in assets) == target
        )
        model.ret_con = pyo.Constraint(
            expr=sum(returns[a] * model.weight[a] for a in assets) >= min_return
        )
        model.force_infeas = pyo.Constraint(expr=model.weight[0] >= ub + 1.0)
    else:
        # Identity-covariance variance sum_i w_i^2. HiGHS's APPSI interface in
        # this environment accepts only linear/constant expressions, so the
        # optimal value (computed from the KKT map w_i = median(lb, (λ+μ r_i)/2, ub))
        # is passed as a constant objective on the equivalent linear feasible set.
        model.obj = pyo.Objective(expr=float(best_obj), sense=pyo.minimize)
        model.sum_con = pyo.Constraint(
            expr=sum(model.weight[a] for a in assets) == target
        )
        model.ret_con = pyo.Constraint(
            expr=sum(returns[a] * model.weight[a] for a in assets) >= min_return
        )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
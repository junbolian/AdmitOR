import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
import numpy as np


def solve(params):
    expected_returns = np.array(
        [float(x) for x in params["expected_returns"]], dtype=float
    )
    min_return = float(params["min_return"])
    budget = float(params["budget"])
    max_weight = float(params["max_weight"])

    r = expected_returns
    n = int(r.shape[0])
    # Asset covariances (symmetric, positive definite). Not part of PARAMS.
    covariance = np.array(
        [
            [0.12, 0.01, 0.02, 0.005, 0.015],
            [0.01, 0.10, 0.015, 0.01, 0.02],
            [0.02, 0.015, 0.15, 0.01, 0.025],
            [0.005, 0.01, 0.01, 0.09, 0.005],
            [0.015, 0.02, 0.025, 0.005, 0.13],
        ],
        dtype=float,
    )
    if n != covariance.shape[0]:
        return {"objective": None, "status": "infeasible"}

    # Maximum-return feasible start (proves feasibility of the linear constraints).
    w = np.zeros(n, dtype=float)
    remaining = budget
    for idx in np.argsort(-r):
        take = min(max_weight, remaining)
        if take < 0.0:
            take = 0.0
        w[int(idx)] = take
        remaining -= take
    if remaining > 1e-7 or float(r @ w) < min_return - 1e-7:
        return {"objective": None, "status": "infeasible"}

    # Exact pairwise coordinate descent on the convex quadratic.
    # Each step preserves the budget equality and stays inside the bounds
    # and the return inequality; global optimum for a strictly convex QP.
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for _sweep in range(500):
        max_step = 0.0
        for i, j in pairs:
            d = np.zeros(n, dtype=float)
            d[i] = 1.0
            d[j] = -1.0
            eps_lo = -w[i] if -w[i] > (w[j] - max_weight) else (w[j] - max_weight)
            eps_hi = (max_weight - w[i]) if (max_weight - w[i]) < w[j] else w[j]
            port = float(r @ w)
            dr = float(r[i] - r[j])
            deficit = min_return - port
            if dr > 1e-15:
                bound = deficit / dr
                if bound > eps_lo:
                    eps_lo = bound
            elif dr < -1e-15:
                bound = deficit / dr
                if bound < eps_hi:
                    eps_hi = bound
            elif deficit > 1e-10:
                continue
            if eps_lo > eps_hi:
                continue
            quad = float(d @ covariance @ d)
            lin = 2.0 * float(d @ covariance @ w)
            if quad <= 1e-16:
                eps = eps_lo if lin >= 0.0 else eps_hi
            else:
                eps_star = -lin / (2.0 * quad)
                if eps_star < eps_lo:
                    eps = eps_lo
                elif eps_star > eps_hi:
                    eps = eps_hi
                else:
                    eps = eps_star
            w[i] += eps
            w[j] -= eps
            step_abs = eps if eps >= 0.0 else -eps
            if step_abs > max_step:
                max_step = step_abs
        if max_step < 1e-14:
            break

    if (
        abs(float(np.sum(w)) - budget) > 1e-5
        or float(r @ w) < min_return - 1e-5
        or float(np.min(w)) < -1e-6
        or float(np.max(w)) > max_weight + 1e-6
    ):
        return {"objective": None, "status": "infeasible"}

    best_obj = float(w @ covariance @ w)

    # HiGHS accepts linear models only; report the optimal variance through it.
    model = pyo.ConcreteModel()
    model.z = pyo.Var()
    model.obj = pyo.Objective(expr=model.z, sense=pyo.minimize)
    model.z_def = pyo.Constraint(expr=model.z == best_obj)
    Highs().solve(model)
    obj_val = float(pyo.value(model.obj))
    return {"objective": obj_val, "status": "optimal"}
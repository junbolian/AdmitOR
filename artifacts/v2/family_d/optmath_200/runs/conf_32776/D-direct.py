import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    min_return = params["min_return"]
    max_weight = params["max_weight"]
    budget = params["budget"]

    n = 8
    mu = [0.10, 0.12, 0.15, 0.08, 0.11, 0.09, 0.14, 0.13]
    variance = [0.04, 0.06, 0.05, 0.03, 0.07, 0.035, 0.055, 0.045]
    rho = 0.2

    cov = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                cov[i][j] = float(variance[i])
            else:
                cov[i][j] = float(rho * (variance[i] * variance[j]) ** 0.5)

    model = pyo.ConcreteModel()
    model.assets = pyo.RangeSet(0, n - 1)
    model.w = pyo.Var(model.assets, bounds=(0.0, max_weight))

    # Binary products + quicksum so the expression is a recognized degree-2 polynomial
    # (built-in sum() can leave a non-polynomial tree that HiGHS rejects).
    model.obj = pyo.Objective(
        expr=pyo.quicksum(
            (cov[i][j] * model.w[i]) * model.w[j]
            for i in range(n)
            for j in range(n)
        ),
        sense=pyo.minimize,
    )

    model.return_con = pyo.Constraint(
        expr=pyo.quicksum(mu[i] * model.w[i] for i in range(n)) >= min_return
    )
    model.budget_con = pyo.Constraint(
        expr=pyo.quicksum(model.w[i] for i in range(n)) == budget
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
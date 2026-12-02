import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    costs = params["costs"]
    total_assignments = params["total_assignments"]
    peaks = range(4)
    aminos = range(5)

    def cost_at(i, j):
        if isinstance(costs, dict):
            if (i, j) in costs:
                return float(costs[(i, j)])
            if i in costs:
                return float(costs[i][j])
        try:
            return float(costs[i][j])
        except (TypeError, IndexError, KeyError):
            return float(costs[i * 5 + j])

    model = pyo.ConcreteModel()
    model.x = pyo.Var(peaks, aminos, within=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost_at(i, j) * model.x[i, j] for i in peaks for j in aminos),
        sense=pyo.minimize,
    )

    def peak_rule(mdl, i):
        return sum(mdl.x[i, j] for j in aminos) <= 1

    def amino_rule(mdl, j):
        return sum(mdl.x[i, j] for i in peaks) <= 1

    model.peak_cap = pyo.Constraint(peaks, rule=peak_rule)
    model.amino_cap = pyo.Constraint(aminos, rule=amino_rule)
    model.exact_assignments = pyo.Constraint(
        expr=sum(model.x[i, j] for i in peaks for j in aminos) == total_assignments
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
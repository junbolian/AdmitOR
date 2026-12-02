import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost_matrix"]
    model = pyo.ConcreteModel()
    model.N = pyo.Set(initialize=range(10))
    model.C = pyo.Set(initialize=range(1, 10))
    model.A = pyo.Set(dimen=2, initialize=[(i, j) for i in range(10) for j in range(10) if i != j])
    model.x = pyo.Var(model.A, domain=pyo.Binary)
    model.u = pyo.Var(model.C, bounds=(1, 9))

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for (i, j) in mdl.A)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def leave_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.N if j != i) == 1
    model.leave = pyo.Constraint(model.N, rule=leave_rule)

    def enter_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.N if i != j) == 1
    model.enter = pyo.Constraint(model.N, rule=enter_rule)

    def mtz_rule(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + 9 * mdl.x[i, j] <= 8
    model.subtour = pyo.Constraint(model.C, model.C, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
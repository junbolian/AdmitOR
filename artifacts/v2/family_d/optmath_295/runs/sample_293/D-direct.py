import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    c = params["transport_cost"]
    s = params["supply"]
    d = params["demand"]
    n_i = len(s)
    n_j = len(d)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n_i), range(n_j), domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(c[i][j] * model.x[i, j] for i in range(n_i) for j in range(n_j)),
        sense=pyo.minimize,
    )

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in range(n_j)) == s[i]

    model.supply_con = pyo.Constraint(range(n_i), rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in range(n_i)) == d[j]

    model.demand_con = pyo.Constraint(range(n_j), rule=demand_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
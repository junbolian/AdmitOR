import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    n_orig = len(supply)
    n_dest = len(demand)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n_orig), range(n_dest), domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in range(n_dest)) == supply[i]

    model.supply_con = pyo.Constraint(range(n_orig), rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in range(n_orig)) == demand[j]

    model.demand_con = pyo.Constraint(range(n_dest), rule=demand_rule)

    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in range(n_orig) for j in range(n_dest)),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
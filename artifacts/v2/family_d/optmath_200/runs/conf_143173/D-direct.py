import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    I = range(len(supply))
    J = range(len(demand))
    model = pyo.ConcreteModel()
    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in J) == supply[i]

    model.supply_con = pyo.Constraint(I, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in I) == demand[j]

    model.demand_con = pyo.Constraint(J, rule=demand_rule)
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in I for j in J),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
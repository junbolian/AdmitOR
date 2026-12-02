import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    cap = params["cap"]

    model = pyo.ConcreteModel()
    I = range(7)
    J = range(6)

    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(cost[i][j] * mdl.x[i, j] for i in I for j in J)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) <= supply[i]

    model.supply_con = pyo.Constraint(I, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in I) == demand[j]

    model.demand_con = pyo.Constraint(J, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= cap[i][j]

    model.cap_con = pyo.Constraint(I, J, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
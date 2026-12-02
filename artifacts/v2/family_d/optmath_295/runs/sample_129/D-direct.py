import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    demand = params["demand"]
    ship_cost = params["ship_cost"]
    capacity = params["capacity"]

    n_fac = len(fixed_cost)
    n_cust = len(demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_fac - 1)
    model.J = pyo.RangeSet(0, n_cust - 1)

    model.y = pyo.Var(model.I, domain=pyo.Binary)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return (
            sum(fixed_cost[i] * mdl.y[i] for i in mdl.I)
            + sum(ship_cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == demand[j]

    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= capacity[i] * mdl.y[i]

    model.cap_con = pyo.Constraint(model.I, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
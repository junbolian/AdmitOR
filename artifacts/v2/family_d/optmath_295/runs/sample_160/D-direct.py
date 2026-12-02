import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost_dc"]
    ship_cost = params["shipping_cost"]
    demand = params["store_demand"]
    capacity = params["dc_capacity"]

    n_dc = len(fixed_cost)
    n_stores = len(demand)

    model = pyo.ConcreteModel()

    model.I = pyo.RangeSet(0, n_dc - 1)
    model.J = pyo.RangeSet(0, n_stores - 1)

    model.open_dc = pyo.Var(model.I, domain=pyo.Binary)
    model.flow = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def meet_demand(m, j):
        return sum(m.flow[i, j] for i in m.I) == demand[j]

    model.demand_cstr = pyo.Constraint(model.J, rule=meet_demand)

    def respect_capacity(m, i):
        return sum(m.flow[i, j] for j in m.J) <= capacity[i] * m.open_dc[i]

    model.capacity_cstr = pyo.Constraint(model.I, rule=respect_capacity)

    def total_cost(m):
        return (
            sum(fixed_cost[i] * m.open_dc[i] for i in m.I)
            + sum(ship_cost[i][j] * m.flow[i, j] for i in m.I for j in m.J)
        )

    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}
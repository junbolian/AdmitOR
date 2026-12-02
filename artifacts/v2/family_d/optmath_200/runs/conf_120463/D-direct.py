import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    num_f = int(params["num_facilities"])
    num_d = int(params["num_dcs"])
    model.facilities = pyo.RangeSet(0, num_f - 1)
    model.dcs = pyo.RangeSet(0, num_d - 1)

    supply = params["supply"]
    demand = params["demand"]

    model.flow = pyo.Var(model.facilities, model.dcs, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.flow[i, j] for j in mod.dcs) == supply[i]
    model.supply_con = pyo.Constraint(model.facilities, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.flow[i, j] for i in mod.facilities) == demand[j]
    model.demand_con = pyo.Constraint(model.dcs, rule=demand_rule)

    def capacity_rule(mod, i, j):
        key = f"cap_{i}_{j}"
        if key in params:
            return mod.flow[i, j] <= params[key]
        return pyo.Constraint.Skip
    model.capacity_con = pyo.Constraint(model.facilities, model.dcs, rule=capacity_rule)

    def total_cost_rule(mod):
        expr = 0
        for i in mod.facilities:
            for j in mod.dcs:
                key = f"cost_{i}_{j}"
                if key in params:
                    expr += params[key] * mod.flow[i, j]
        return expr
    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
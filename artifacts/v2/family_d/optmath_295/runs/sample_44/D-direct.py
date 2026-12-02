import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    variable_costs = params["variable_costs"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    factories = range(5)
    months = range(6)

    model = pyo.ConcreteModel()
    model.operate = pyo.Var(factories, months, domain=pyo.Binary)
    model.produce = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(
            fixed_costs[f] * mdl.operate[f, t] + variable_costs[f] * mdl.produce[f, t]
            for f in factories
            for t in months
        )

    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def lower_bound(mdl, f, t):
        return mdl.produce[f, t] >= min_production[f] * mdl.operate[f, t]

    model.min_output = pyo.Constraint(factories, months, rule=lower_bound)

    def upper_bound(mdl, f, t):
        return mdl.produce[f, t] <= max_production[f] * mdl.operate[f, t]

    model.max_output = pyo.Constraint(factories, months, rule=upper_bound)

    def meet_demand(mdl, t):
        return sum(mdl.produce[f, t] for f in factories) >= demand[t]

    model.demand_req = pyo.Constraint(months, rule=meet_demand)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
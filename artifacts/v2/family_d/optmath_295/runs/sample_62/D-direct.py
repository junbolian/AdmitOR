import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    F = range(6)
    T = range(5)

    model = pyo.ConcreteModel()
    model.run = pyo.Var(F, T, domain=pyo.Binary)
    model.prod = pyo.Var(F, T, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(
            fixed_cost[f] * model.run[f, t] + variable_cost[f] * model.prod[f, t]
            for f in F for t in T
        ),
        sense=pyo.minimize,
    )

    model.prod_bounds = pyo.ConstraintList()
    for f in F:
        for t in T:
            model.prod_bounds.add(
                model.prod[f, t] >= min_production[f] * model.run[f, t]
            )
            model.prod_bounds.add(
                model.prod[f, t] <= max_production[f] * model.run[f, t]
            )

    model.meet_demand = pyo.ConstraintList()
    for t in T:
        model.meet_demand.add(sum(model.prod[f, t] for f in F) >= demand[t])

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
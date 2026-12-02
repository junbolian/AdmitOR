import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    n_factories = len(fixed_cost)
    n_months = len(demand)

    model = pyo.ConcreteModel()
    model.F = pyo.RangeSet(0, n_factories - 1)
    model.M = pyo.RangeSet(0, n_months - 1)

    model.run = pyo.Var(model.M, model.F, domain=pyo.Binary)
    model.prod = pyo.Var(model.M, model.F, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            fixed_cost[f] * mdl.run[mo, f] + variable_cost[f] * mdl.prod[mo, f]
            for mo in mdl.M for f in mdl.F
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(mdl, mo, f):
        return mdl.prod[mo, f] >= min_production[f] * mdl.run[mo, f]

    model.min_prod_con = pyo.Constraint(model.M, model.F, rule=min_prod_rule)

    def max_prod_rule(mdl, mo, f):
        return mdl.prod[mo, f] <= max_production[f] * mdl.run[mo, f]

    model.max_prod_con = pyo.Constraint(model.M, model.F, rule=max_prod_rule)

    def demand_rule(mdl, mo):
        return sum(mdl.prod[mo, f] for f in mdl.F) >= demand[mo]

    model.demand_con = pyo.Constraint(model.M, rule=demand_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
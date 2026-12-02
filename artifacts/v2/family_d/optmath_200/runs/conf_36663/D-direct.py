import pyomo.environ as pyo

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    min_production = params["min_production"]
    max_production = params["max_production"]
    demand = params["demand"]

    factories = range(len(variable_cost))
    months = range(len(demand))

    model = pyo.ConcreteModel()
    model.run = pyo.Var(factories, months, domain=pyo.Binary)
    model.prod = pyo.Var(factories, months, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(
            fixed_cost[f][t] * m.run[f, t] + variable_cost[f] * m.prod[f, t]
            for f in factories
            for t in months
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_prod_rule(m, f, t):
        return m.prod[f, t] >= min_production[f][t] * m.run[f, t]

    model.min_prod_con = pyo.Constraint(factories, months, rule=min_prod_rule)

    def max_prod_rule(m, f, t):
        return m.prod[f, t] <= max_production[f][t] * m.run[f, t]

    model.max_prod_con = pyo.Constraint(factories, months, rule=max_prod_rule)

    def demand_rule(m, t):
        return sum(m.prod[f, t] for f in factories) >= demand[t]

    model.demand_con = pyo.Constraint(months, rule=demand_rule)

    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    factories = range(len(params["fixed_cost"]))
    months = range(len(params["demand"]))
    model.F = pyo.Set(initialize=factories)
    model.T = pyo.Set(initialize=months)

    model.run = pyo.Var(model.F, model.T, domain=pyo.Binary)
    model.prod = pyo.Var(model.F, model.T, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            params["fixed_cost"][f] * mdl.run[f, t] + params["var_cost"][f] * mdl.prod[f, t]
            for f in mdl.F for t in mdl.T
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def min_rule(mdl, f, t):
        return mdl.prod[f, t] >= params["min_prod"][f] * mdl.run[f, t]
    model.min_con = pyo.Constraint(model.F, model.T, rule=min_rule)

    def max_rule(mdl, f, t):
        return mdl.prod[f, t] <= params["max_prod"][f] * mdl.run[f, t]
    model.max_con = pyo.Constraint(model.F, model.T, rule=max_rule)

    def dem_rule(mdl, t):
        return sum(mdl.prod[f, t] for f in mdl.F) >= params["demand"][t]
    model.dem_con = pyo.Constraint(model.T, rule=dem_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}
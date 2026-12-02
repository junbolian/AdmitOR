import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    pattern_yields = params["pattern_yields"]
    demands = params["demands"]
    pattern_upper_bounds = params["pattern_upper_bounds"]
    model = pyo.ConcreteModel()
    patterns = range(10)
    clients = range(4)
    model.x = pyo.Var(patterns, within=pyo.NonNegativeIntegers)
    for p in patterns:
        model.x[p].setub(pattern_upper_bounds[p])
    def demand_rule(mdl, c):
        return sum(pattern_yields[p][c] * mdl.x[p] for p in patterns) >= demands[c]
    model.demand_con = pyo.Constraint(clients, rule=demand_rule)
    model.obj = pyo.Objective(expr=sum(model.x[p] for p in patterns), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'solve failed'}
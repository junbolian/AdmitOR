import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cargo_weights = params["cargo_weights"]
    vehicle_capacity = params["vehicle_capacity"]
    n = len(cargo_weights)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.V = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, model.V, within=pyo.Binary)
    model.y = pyo.Var(model.V, within=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[v] for v in model.V), sense=pyo.minimize)
    def assign_rule(mod, i):
        return sum(mod.x[i, v] for v in mod.V) == 1
    model.assign_con = pyo.Constraint(model.I, rule=assign_rule)
    def cap_rule(mod, v):
        return sum(cargo_weights[i] * mod.x[i, v] for i in mod.I) <= vehicle_capacity * mod.y[v]
    model.cap_con = pyo.Constraint(model.V, rule=cap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
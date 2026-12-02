import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    spot_durations = params["spot_durations"]
    slot_capacity = params["slot_capacity"]
    n = len(spot_durations)
    spots = range(n)
    slots = range(n)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(spots, slots, domain=pyo.Binary)
    model.y = pyo.Var(slots, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[j] for j in slots), sense=pyo.minimize)
    def assign_rule(m, i):
        return sum(m.x[i, j] for j in slots) == 1
    model.assign_con = pyo.Constraint(spots, rule=assign_rule)
    def cap_rule(m, j):
        return sum(spot_durations[i] * m.x[i, j] for i in spots) <= slot_capacity * m.y[j]
    model.cap_con = pyo.Constraint(slots, rule=cap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
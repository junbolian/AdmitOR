import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["truck_capacity"]
    weights = params["shipment_weights"]
    n = len(weights)
    items = range(n)
    trucks = range(n)

    model = pyo.ConcreteModel()
    model.x = pyo.Var(items, trucks, domain=pyo.Binary)
    model.y = pyo.Var(trucks, domain=pyo.Binary)

    model.obj = pyo.Objective(expr=sum(model.y[t] for t in trucks), sense=pyo.minimize)

    def assign_rule(m, i):
        return sum(m.x[i, t] for t in trucks) == 1
    model.assign = pyo.Constraint(items, rule=assign_rule)

    def cap_rule(m, t):
        return sum(weights[i] * m.x[i, t] for i in items) <= capacity * m.y[t]
    model.cap = pyo.Constraint(trucks, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}
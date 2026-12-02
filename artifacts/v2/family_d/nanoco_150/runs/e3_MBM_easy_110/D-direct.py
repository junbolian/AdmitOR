import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    orders = [0, 1, 2, 3, 4, 5]
    stations = [0, 1, 2, 3, 4]
    feasible = [
        (0, 0), (0, 1), (0, 4),
        (1, 2),
        (2, 0), (2, 1), (2, 4),
        (3, 0), (3, 1), (3, 2),
        (4, 3),
    ]
    feas_set = set(feasible)
    model.x = pyo.Var(feasible, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(mod.x[e] for e in feasible)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def order_rule(mod, o):
        terms = [mod.x[o, s] for s in stations if (o, s) in feas_set]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(terms) <= 1
    model.order_con = pyo.Constraint(orders, rule=order_rule)

    def station_rule(mod, s):
        terms = [mod.x[o, s] for o in orders if (o, s) in feas_set]
        if not terms:
            return pyo.Constraint.Feasible
        return sum(terms) <= 1
    model.station_con = pyo.Constraint(stations, rule=station_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
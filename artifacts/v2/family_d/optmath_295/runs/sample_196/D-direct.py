import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["truck_capacity"]
    weights = params["good_weights"]
    n = len(weights)
    goods = range(n)
    trucks = range(n)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(goods, trucks, within=pyo.Binary)
    model.y = pyo.Var(trucks, within=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[t] for t in trucks), sense=pyo.minimize)

    def assign_rule(mod, g):
        return sum(mod.x[g, t] for t in trucks) == 1
    model.assign_con = pyo.Constraint(goods, rule=assign_rule)

    def capacity_rule(mod, t):
        return sum(weights[g] * mod.x[g, t] for g in goods) <= capacity * mod.y[t]
    model.capacity_con = pyo.Constraint(trucks, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}
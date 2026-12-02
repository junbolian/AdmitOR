import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bin_capacity = params["bin_capacity"]
    item_weights = params["item_weights"]
    n = len(item_weights)
    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=range(n))
    model.J = pyo.Set(initialize=range(n))
    model.x = pyo.Var(model.I, model.J, within=pyo.Binary)
    model.y = pyo.Var(model.J, within=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[j] for j in model.J), sense=pyo.minimize)
    def assign_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.J) == 1
    model.assign_con = pyo.Constraint(model.I, rule=assign_rule)
    def cap_rule(mod, j):
        return sum(item_weights[i] * mod.x[i, j] for i in mod.I) <= bin_capacity * mod.y[j]
    model.cap_con = pyo.Constraint(model.J, rule=cap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
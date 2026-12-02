import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cpu_cap = params["cpu_capacity"]
    mem_cap = params["mem_capacity"]
    cpu_dem = params["cpu_demand"]
    mem_dem = params["mem_demand"]

    model = pyo.ConcreteModel()
    model.V = pyo.RangeSet(0, 9)
    model.S = pyo.RangeSet(0, 9)

    model.x = pyo.Var(model.V, model.S, domain=pyo.Binary)
    model.y = pyo.Var(model.S, domain=pyo.Binary)

    def assign_rule(mod, v):
        return sum(mod.x[v, s] for s in mod.S) == 1
    model.assign_con = pyo.Constraint(model.V, rule=assign_rule)

    def cpu_rule(mod, s):
        return sum(cpu_dem[v] * mod.x[v, s] for v in mod.V) <= cpu_cap * mod.y[s]
    model.cpu_con = pyo.Constraint(model.S, rule=cpu_rule)

    def mem_rule(mod, s):
        return sum(mem_dem[v] * mod.x[v, s] for v in mod.V) <= mem_cap * mod.y[s]
    model.mem_con = pyo.Constraint(model.S, rule=mem_rule)

    model.obj = pyo.Objective(expr=sum(model.y[s] for s in model.S), sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
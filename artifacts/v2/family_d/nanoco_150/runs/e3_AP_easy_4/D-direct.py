import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cycle_time = params["cycle_time"]
    n = len(cycle_time)
    model = pyo.ConcreteModel()
    model.arms = pyo.RangeSet(0, n - 1)
    model.stations = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.arms, model.stations, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(cycle_time[i][j] * mod.x[i, j] for i in mod.arms for j in mod.stations)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def arm_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.stations) == 1

    model.arm_con = pyo.Constraint(model.arms, rule=arm_rule)

    def station_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.arms) == 1

    model.station_con = pyo.Constraint(model.stations, rule=station_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
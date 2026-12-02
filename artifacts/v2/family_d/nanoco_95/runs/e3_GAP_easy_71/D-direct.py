import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    tasks = range(7)
    vms = [1, 2, 3]
    usage = {
        1: params["usage_VM1"],
        2: params["usage_VM2"],
        3: params["usage_VM3"],
    }
    cost = {
        1: params["cost_VM1"],
        2: params["cost_VM2"],
        3: params["cost_VM3"],
    }
    capacity = {
        1: params["capacity_VM1"],
        2: params["capacity_VM2"],
        3: params["capacity_VM3"],
    }
    model.x = pyo.Var(tasks, vms, domain=pyo.Binary)

    def assign_rule(m, t):
        return sum(m.x[t, v] for v in vms) == 1
    model.assign = pyo.Constraint(tasks, rule=assign_rule)

    def cap_rule(m, v):
        return sum(usage[v][t] * m.x[t, v] for t in tasks) <= capacity[v]
    model.capacity_con = pyo.Constraint(vms, rule=cap_rule)

    def obj_rule(m):
        return sum(cost[v][t] * m.x[t, v] for t in tasks for v in vms)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
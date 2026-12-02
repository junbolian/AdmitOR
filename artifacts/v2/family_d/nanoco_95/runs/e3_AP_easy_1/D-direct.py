import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost_matrix"]
    n = 5
    model = pyo.ConcreteModel()
    model.vms = pyo.RangeSet(0, n - 1)
    model.nodes = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.vms, model.nodes, domain=pyo.Binary)

    def total_cost(mod):
        return sum(cost[i][j] * mod.assign[i, j] for i in mod.vms for j in mod.nodes)
    model.total_cost = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def one_node_per_vm(mod, i):
        return sum(mod.assign[i, j] for j in mod.nodes) == 1
    model.vm_to_one = pyo.Constraint(model.vms, rule=one_node_per_vm)

    def one_vm_per_node(mod, j):
        return sum(mod.assign[i, j] for i in mod.vms) == 1
    model.node_to_one = pyo.Constraint(model.nodes, rule=one_vm_per_node)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
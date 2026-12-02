import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    for ii in range(10):
        _ = params[f"node{ii}_x"]
        _ = params[f"node{ii}_y"]
    num_v = int(params["num_vehicles"])
    nodes = list(range(10))
    customers = list(range(1, 10))
    V = list(range(num_v))
    n = len(customers)
    dist = {}
    for i in nodes:
        dist[i, i] = 0.0
        for j in range(i + 1, 10):
            val = float(params[f"dist_{i}_{j}"])
            dist[i, j] = val
            dist[j, i] = val
    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, V, domain=pyo.Binary)
    model.u = pyo.Var(customers, V, bounds=(1, n))

    def obj_rule(mod):
        return sum(dist[i, j] * mod.x[i, j, k] for i in nodes for j in nodes for k in V)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def no_loop_rule(mod, i, k):
        return mod.x[i, i, k] == 0
    model.no_loop = pyo.Constraint(nodes, V, rule=no_loop_rule)

    def visit_rule(mod, j):
        return sum(mod.x[i, j, k] for i in nodes if i != j for k in V) == 1
    model.visit = pyo.Constraint(customers, rule=visit_rule)

    def leave_rule(mod, k):
        return sum(mod.x[0, j, k] for j in customers) == 1
    model.leave = pyo.Constraint(V, rule=leave_rule)

    def ret_rule(mod, k):
        return sum(mod.x[i, 0, k] for i in customers) == 1
    model.ret = pyo.Constraint(V, rule=ret_rule)

    def flow_rule(mod, j, k):
        inflow = sum(mod.x[i, j, k] for i in nodes if i != j)
        outflow = sum(mod.x[j, i, k] for i in nodes if i != j)
        return inflow == outflow
    model.flow = pyo.Constraint(customers, V, rule=flow_rule)

    def mtz_rule(mod, i, j, k):
        if i == j:
            return pyo.Constraint.Skip
        return mod.u[i, k] - mod.u[j, k] + n * mod.x[i, j, k] <= n - 1
    model.mtz = pyo.Constraint(customers, customers, V, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
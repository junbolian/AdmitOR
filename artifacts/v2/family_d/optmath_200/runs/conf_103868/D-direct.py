import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = list(range(8))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    model.x = pyo.Var(arcs, domain=pyo.Binary)

    def obj_rule(m):
        return sum(params[f"cost_{i}_{j}"] * m.x[i, j] for (i, j) in arcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, k):
        outflow = sum(m.x[k, j] for j in nodes if j != k)
        inflow = sum(m.x[i, k] for i in nodes if i != k)
        if k == 0:
            return outflow - inflow == params["net_supply_node_0"]
        if k == 7:
            return inflow - outflow == params["net_demand_node_7"]
        return inflow - outflow == 0

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
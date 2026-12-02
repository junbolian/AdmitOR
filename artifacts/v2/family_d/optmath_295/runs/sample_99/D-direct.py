import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    net_demand = params["net_demand"]
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    capacity = params["capacity"]
    num_nodes = params["num_nodes"]

    nodes = list(range(num_nodes))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    arc_idx = {arc: k for k, arc in enumerate(arcs)}

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.y = pyo.Var(model.arcs, domain=pyo.Binary)
    model.x = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(
            fixed_cost[arc_idx[a]] * m.y[a] + variable_cost[arc_idx[a]] * m.x[a]
            for a in arcs
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(m, i, j):
        k = arc_idx[(i, j)]
        return m.x[i, j] <= capacity[k] * m.y[i, j]

    model.cap = pyo.Constraint(model.arcs, rule=cap_rule)

    def balance_rule(m, n):
        inflow = sum(m.x[i, n] for i in nodes if i != n)
        outflow = sum(m.x[n, j] for j in nodes if j != n)
        return inflow - outflow == net_demand[n]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
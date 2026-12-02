import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    arcs = [
        (0, 1), (0, 6), (0, 8), (1, 2), (2, 3), (2, 7), (3, 4),
        (4, 5), (4, 7), (4, 8), (5, 6), (6, 7), (6, 8), (7, 8), (8, 9)
    ]
    cap = {(i, j): params[f"capacity_{i}_{j}"] for (i, j) in arcs}
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}
    _coords = [params[f"coord_node_{n}"] for n in range(10)]

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    model.throughput = pyo.Var(domain=pyo.NonNegativeReals)

    def cap_rule(m, i, j):
        return m.flow[i, j] <= cap[i, j]
    model.capacity_limits = pyo.Constraint(arcs, rule=cap_rule)

    def balance_rule(m, node):
        incoming = sum(m.flow[i, j] for (i, j) in arcs if j == node)
        outgoing = sum(m.flow[i, j] for (i, j) in arcs if i == node)
        if node == 0:
            return outgoing - incoming == m.throughput
        elif node == 9:
            return incoming - outgoing == m.throughput
        else:
            return incoming - outgoing == 0
    model.balance = pyo.Constraint(range(10), rule=balance_rule)

    model.obj = pyo.Objective(expr=model.throughput, sense=pyo.maximize)
    Highs().solve(model)
    try:
        max_flow = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}

    model.max_flow_fix = pyo.Constraint(expr=model.throughput == max_flow)
    model.obj.deactivate()
    model.obj_cost = pyo.Objective(
        expr=sum(cost[i, j] * model.flow[i, j] for (i, j) in arcs),
        sense=pyo.minimize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj_cost))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
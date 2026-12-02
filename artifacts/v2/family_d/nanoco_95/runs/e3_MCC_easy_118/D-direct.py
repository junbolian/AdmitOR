import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5]
    arcs = [
        (0, 1), (0, 2), (0, 5),
        (1, 0), (1, 2),
        (2, 0), (2, 1), (2, 3),
        (3, 2), (3, 4),
        (4, 1), (4, 2), (4, 3), (4, 5),
        (5, 0), (5, 3), (5, 4),
    ]
    cost = {}
    cap = {}
    lb = {}
    for i, j in arcs:
        cost[(i, j)] = params[f"cost_{i}_{j}"]
        cap[(i, j)] = params[f"cap_{i}_{j}"]
        lb[(i, j)] = 0.0
    lb[(0, 1)] = params["min_flow_0_1"]
    lb[(1, 0)] = params["min_flow_1_0"]
    lb[(1, 2)] = params["min_flow_1_2"]
    lb[(2, 1)] = params["min_flow_2_1"]
    lb[(2, 3)] = params["min_flow_2_3"]
    lb[(3, 4)] = params["min_flow_3_4"]
    lb[(4, 1)] = params["min_flow_4_1"]

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    for i, j in arcs:
        model.flow[i, j].setlb(lb[(i, j)])
        model.flow[i, j].setub(cap[(i, j)])

    def balance_rule(mdl, n):
        inflow = sum(mdl.flow[i, j] for i, j in arcs if j == n)
        outflow = sum(mdl.flow[i, j] for i, j in arcs if i == n)
        return inflow == outflow

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    def obj_rule(mdl):
        return sum(cost[(i, j)] * mdl.flow[i, j] for i, j in arcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
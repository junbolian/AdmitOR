import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacity = list(params["arc_capacity"])
    arc_cost = list(params["arc_cost"])
    node_x = list(params["node_x"])
    node_y = list(params["node_y"])
    demand = list(params["demand"])

    arcs = [
        (0, 1), (1, 0), (0, 4), (4, 0), (1, 2), (2, 1), (1, 3), (3, 1),
        (1, 5), (5, 1), (1, 6), (6, 1), (2, 3), (3, 2), (3, 4), (4, 3),
        (4, 5), (5, 4), (5, 6), (6, 5), (5, 9), (9, 5), (6, 7), (7, 6),
        (7, 8), (8, 7), (7, 9), (9, 7), (8, 9), (9, 8)
    ]
    num_arcs = len(arcs)
    origins = [1, 7]
    destinations = [4, 9]

    out_arcs = {n: [] for n in range(10)}
    in_arcs = {n: [] for n in range(10)}
    for a, (src, dst) in enumerate(arcs):
        out_arcs[src].append(a)
        in_arcs[dst].append(a)

    model = pyo.ConcreteModel()
    model.K = pyo.Set(initialize=[0, 1])
    model.N = pyo.Set(initialize=range(10))
    model.A = pyo.Set(initialize=range(num_arcs))

    model.flow = pyo.Var(model.K, model.A, domain=pyo.NonNegativeReals)
    model.max_util = pyo.Var(domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(expr=model.max_util, sense=pyo.minimize)

    def cap_rule(mod, a):
        return sum(mod.flow[k, a] for k in mod.K) <= arc_capacity[a]
    model.cap_con = pyo.Constraint(model.A, rule=cap_rule)

    def util_rule(mod, a):
        return sum(mod.flow[k, a] for k in mod.K) <= mod.max_util * arc_capacity[a]
    model.util_con = pyo.Constraint(model.A, rule=util_rule)

    def balance_rule(mod, k, n):
        outflow = sum(mod.flow[k, a] for a in out_arcs[n])
        inflow = sum(mod.flow[k, a] for a in in_arcs[n])
        if n == origins[k]:
            net = demand[k]
        elif n == destinations[k]:
            net = -demand[k]
        else:
            net = 0.0
        return outflow - inflow == net
    model.balance = pyo.Constraint(model.K, model.N, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
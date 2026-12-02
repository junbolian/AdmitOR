import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacity = params["arc_capacity"]
    arc_cost = params["arc_cost"]
    d1 = params["demand_commodity_1"]
    d2 = params["demand_commodity_2"]

    arcs = [
        (0, 1), (1, 0), (0, 5), (5, 0), (0, 7), (7, 0), (0, 8), (8, 0), (0, 9), (9, 0),
        (1, 2), (2, 1), (2, 3), (3, 2), (2, 9), (9, 2), (3, 4), (4, 3), (4, 5), (5, 4),
        (5, 6), (6, 5), (6, 7), (7, 6), (6, 9), (9, 6), (7, 8), (8, 7), (8, 9), (9, 8)
    ]
    nodes = list(range(10))
    commodities = [1, 2]
    demands = {1: d1, 2: d2}
    sources = {1: 5, 2: 3}
    sinks = {1: 4, 2: 0}

    out_arcs = {n: [] for n in nodes}
    in_arcs = {n: [] for n in nodes}
    for a, (i, j) in enumerate(arcs):
        out_arcs[i].append(a)
        in_arcs[j].append(a)

    model = pyo.ConcreteModel()
    model.A = pyo.RangeSet(0, len(arcs) - 1)
    model.K = pyo.Set(initialize=commodities)
    model.N = pyo.Set(initialize=nodes)
    model.flow = pyo.Var(model.K, model.A, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(arc_cost[a] * sum(m.flow[k, a] for k in m.K) for a in m.A)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(m, a):
        return sum(m.flow[k, a] for k in m.K) <= arc_capacity[a]
    model.capacity = pyo.Constraint(model.A, rule=cap_rule)

    def balance_rule(m, k, n):
        outflow = sum(m.flow[k, a] for a in out_arcs[n])
        inflow = sum(m.flow[k, a] for a in in_arcs[n])
        if n == sources[k]:
            return outflow - inflow == demands[k]
        elif n == sinks[k]:
            return inflow - outflow == demands[k]
        else:
            return outflow - inflow == 0
    model.balance = pyo.Constraint(model.K, model.N, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
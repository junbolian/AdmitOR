import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    costs = params["costs"]
    demands = params["demands"]
    num_nodes = params["num_nodes"]
    num_commodities = params["num_commodities"]

    arcs = [
        (0, 1), (1, 0), (0, 3), (3, 0), (0, 5), (5, 0), (0, 6), (6, 0),
        (0, 7), (7, 0), (1, 2), (2, 1), (1, 5), (5, 1), (1, 6), (6, 1),
        (2, 3), (3, 2), (2, 6), (6, 2), (3, 4), (4, 3), (4, 5), (5, 4),
        (4, 6), (6, 4), (4, 7), (7, 4), (5, 6), (6, 5), (5, 7), (7, 5),
        (6, 7), (7, 6)
    ]
    origins = [3, 1]
    destinations = [7, 5]

    model = pyo.ConcreteModel()
    model.A = pyo.RangeSet(0, len(arcs) - 1)
    model.K = pyo.RangeSet(0, num_commodities - 1)
    model.N = pyo.RangeSet(0, num_nodes - 1)

    model.flow = pyo.Var(model.K, model.A, domain=pyo.NonNegativeReals)
    model.z = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.z, sense=pyo.minimize)

    def util_rule(mod, a):
        return sum(mod.flow[k, a] for k in mod.K) <= mod.z * capacities[a]

    model.util_con = pyo.Constraint(model.A, rule=util_rule)

    def balance_rule(mod, k, n):
        outflow = sum(mod.flow[k, a] for a in mod.A if arcs[a][0] == n)
        inflow = sum(mod.flow[k, a] for a in mod.A if arcs[a][1] == n)
        net = outflow - inflow
        if n == origins[k]:
            return net == demands[k]
        elif n == destinations[k]:
            return net == -demands[k]
        else:
            return net == 0

    model.balance = pyo.Constraint(model.K, model.N, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
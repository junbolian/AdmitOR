import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    nodes = list(range(9))
    commodities = [1, 2]
    arcs = [
        (0, 1), (1, 0), (0, 3), (3, 0), (0, 5), (5, 0),
        (1, 2), (2, 1), (1, 7), (7, 1), (2, 3), (3, 2),
        (2, 6), (6, 2), (2, 7), (7, 2), (3, 4), (4, 3),
        (4, 5), (5, 4), (4, 6), (6, 4), (5, 6), (6, 5),
        (6, 7), (7, 6), (7, 8), (8, 7),
    ]
    undirected = [
        (0, 1), (0, 3), (0, 5), (1, 2), (1, 7), (2, 3), (2, 6),
        (2, 7), (3, 4), (4, 5), (4, 6), (5, 6), (6, 7), (7, 8),
    ]

    def as_arc_map(data):
        if isinstance(data, dict):
            norm = {}
            for key, val in data.items():
                if isinstance(key, tuple) and len(key) == 2:
                    norm[(int(key[0]), int(key[1]))] = val
                elif isinstance(key, str):
                    cleaned = key.replace("(", "").replace(")", "").replace("-", ",")
                    parts = [p.strip() for p in cleaned.split(",")]
                    if len(parts) == 2:
                        norm[(int(parts[0]), int(parts[1]))] = val
            out = {}
            for i, j in arcs:
                if (i, j) in norm:
                    out[(i, j)] = norm[(i, j)]
                elif (j, i) in norm:
                    out[(i, j)] = norm[(j, i)]
                else:
                    raise KeyError((i, j))
            return out
        if isinstance(data, (list, tuple)):
            if len(data) > 0 and isinstance(data[0], (list, tuple)):
                if (
                    len(data) == len(arcs)
                    and 3 <= len(data[0]) <= 4
                    and all(not isinstance(data[0][t], (list, tuple)) for t in range(min(3, len(data[0]))))
                    and not (len(data) == 9 and len(data[0]) == 9)
                ):
                    out = {(int(rec[0]), int(rec[1])): rec[2] for rec in data}
                    for i, j in arcs:
                        if (i, j) not in out:
                            out[(i, j)] = out[(j, i)]
                    return out
                return {(i, j): data[i][j] for i, j in arcs}
            if len(data) == len(arcs):
                return {arc: data[k] for k, arc in enumerate(arcs)}
            if len(data) == len(undirected):
                out = {}
                for k, (a, b) in enumerate(undirected):
                    out[(a, b)] = data[k]
                    out[(b, a)] = data[k]
                return out
        raise TypeError("Unrecognized arc parameter layout")

    cap = as_arc_map(params["arc_capacity"])
    cost = as_arc_map(params["arc_cost"])
    demand1 = params["demand_commodity1"]
    demand2 = params["demand_commodity2"]

    model = pyo.ConcreteModel()
    model.ARCS = pyo.Set(initialize=arcs, dimen=2)
    model.flow = pyo.Var(commodities, model.ARCS, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(cost[i, j] * (mdl.flow[1, i, j] + mdl.flow[2, i, j]) for i, j in arcs)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i, j):
        return mdl.flow[1, i, j] + mdl.flow[2, i, j] <= cap[i, j]

    model.capacity_con = pyo.Constraint(model.ARCS, rule=capacity_rule)

    def balance_rule(mdl, k, n):
        outflow = sum(mdl.flow[k, i, j] for i, j in arcs if i == n)
        inflow = sum(mdl.flow[k, i, j] for i, j in arcs if j == n)
        if k == 1:
            if n == 3:
                supply = demand1
            elif n == 2:
                supply = -demand1
            else:
                supply = 0
        else:
            if n == 6:
                supply = demand2
            elif n == 1:
                supply = -demand2
            else:
                supply = 0
        return outflow - inflow == supply

    model.balance_con = pyo.Constraint(commodities, nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
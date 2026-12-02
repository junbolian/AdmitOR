import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    Q = params["max_route_nodes"]
    nodes = list(range(12))
    customers = list(range(1, 12))

    def dist(i, j):
        if i == j:
            return 0.0
        a, b = (i, j) if i < j else (j, i)
        return params[f"distance_{a}_{b}"]

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(
        initialize=((i, j) for i in nodes for j in customers if i != j),
        dimen=2,
    )
    model.x = pyo.Var(model.arcs, domain=pyo.Binary)
    model.f = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(dist(i, j) * mdl.x[i, j] for (i, j) in mdl.arcs)

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_parent_rule(mdl, j):
        return sum(mdl.x[i, j] for i in nodes if i != j) == 1

    model.one_parent = pyo.Constraint(customers, rule=one_parent_rule)

    def flow_balance_rule(mdl, j):
        inflow = sum(mdl.f[i, j] for i in nodes if i != j)
        outflow = sum(mdl.f[j, k] for k in customers if k != j)
        return inflow - outflow == 1

    model.flow_balance = pyo.Constraint(customers, rule=flow_balance_rule)

    def cap_rule(mdl, i, j):
        return mdl.f[i, j] <= Q * mdl.x[i, j]

    model.capacity = pyo.Constraint(model.arcs, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
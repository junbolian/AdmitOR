import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost_matrix"]
    Q = params["branch_capacity"]
    n_nodes = params["num_nodes_total"]
    n_drops = params["num_drop_zones"]

    model = pyo.ConcreteModel()
    model.nodes = pyo.Set(initialize=range(n_nodes))
    model.drops = pyo.Set(initialize=range(1, n_drops + 1))

    def arc_init(m):
        return [(i, j) for i in range(n_nodes) for j in range(1, n_drops + 1) if i != j]
    model.arcs = pyo.Set(initialize=arc_init, dimen=2)

    model.y = pyo.Var(model.arcs, domain=pyo.Binary)
    model.f = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(cost[i][j] * m.y[i, j] for (i, j) in m.arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def parent_rule(m, j):
        return sum(m.y[i, j] for i in m.nodes if (i, j) in m.arcs) == 1
    model.one_parent = pyo.Constraint(model.drops, rule=parent_rule)

    def balance_rule(m, k):
        inflow = sum(m.f[i, k] for i in m.nodes if (i, k) in m.arcs)
        outflow = sum(m.f[k, j] for j in m.drops if (k, j) in m.arcs)
        return inflow - outflow == 1
    model.flow_balance = pyo.Constraint(model.drops, rule=balance_rule)

    def upper_rule(m, i, j):
        return m.f[i, j] <= Q * m.y[i, j]
    model.cap_upper = pyo.Constraint(model.arcs, rule=upper_rule)

    def lower_rule(m, i, j):
        return m.f[i, j] >= m.y[i, j]
    model.cap_lower = pyo.Constraint(model.arcs, rule=lower_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
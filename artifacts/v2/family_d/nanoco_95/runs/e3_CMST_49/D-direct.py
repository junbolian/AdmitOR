import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    max_q = params["max_turbines_per_feeder"]
    cost = params["cable_cost_matrix"]
    _coords = params["node_coordinates"]
    nodes = list(range(16))
    turbines = list(range(1, 16))
    arcs = [(i, j) for i in nodes for j in turbines if i != j]
    model = pyo.ConcreteModel()
    model.ARCS = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.ARCS, domain=pyo.Binary)
    model.f = pyo.Var(model.ARCS, domain=pyo.NonNegativeReals)
    M = 15

    def one_parent_rule(m, j):
        return sum(m.x[i, j] for i in nodes if i != j) == 1
    model.one_parent = pyo.Constraint(turbines, rule=one_parent_rule)

    def flow_bal_rule(m, j):
        inflow = sum(m.f[i, j] for i in nodes if i != j)
        outflow = sum(m.f[j, k] for k in turbines if k != j)
        return inflow - outflow == 1
    model.flow_bal = pyo.Constraint(turbines, rule=flow_bal_rule)

    def root_flow_rule(m):
        return sum(m.f[0, k] for k in turbines) == 15
    model.root_flow = pyo.Constraint(rule=root_flow_rule)

    def link_rule(m, i, j):
        return m.f[i, j] <= M * m.x[i, j]
    model.link = pyo.Constraint(model.ARCS, rule=link_rule)

    def cap_rule(m, j):
        return m.f[0, j] <= max_q
    model.capacity = pyo.Constraint(turbines, rule=cap_rule)

    def obj_rule(m):
        return sum(cost[i][j] * m.x[i, j] for (i, j) in arcs)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
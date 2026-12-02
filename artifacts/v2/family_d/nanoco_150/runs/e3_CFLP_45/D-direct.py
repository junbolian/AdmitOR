import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    capacities = params["capacities"]
    demands = params["demands"]
    latency_matrix = params["latency_matrix"]
    site_coordinates = params["site_coordinates"]
    node_coordinates = params["node_coordinates"]

    n_nodes = len(demands)
    n_sites = len(fixed_costs)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_nodes - 1)
    model.J = pyo.RangeSet(0, n_sites - 1)

    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(m):
        fixed = sum(fixed_costs[j] * m.y[j] for j in m.J)
        latency = sum(latency_matrix[i][j] * m.x[i, j] for i in m.I for j in m.J)
        return fixed + latency
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(m, i):
        return sum(m.x[i, j] for j in m.J) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def cap_rule(m, j):
        return sum(demands[i] * m.x[i, j] for i in m.I) <= capacities[j] * m.y[j]
    model.capacity = pyo.Constraint(model.J, rule=cap_rule)

    def link_rule(m, i, j):
        return m.x[i, j] <= m.y[j]
    model.link = pyo.Constraint(model.I, model.J, rule=link_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
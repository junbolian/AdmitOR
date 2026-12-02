import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    distance_cost = params["distance_cost"]
    num_neighborhoods = params["num_neighborhoods"]
    num_candidates = params["num_candidates"]

    model = pyo.ConcreteModel()
    model.neighborhoods = pyo.RangeSet(0, num_neighborhoods - 1)
    model.candidates = pyo.RangeSet(0, num_candidates - 1)

    model.open_wh = pyo.Var(model.candidates, domain=pyo.Binary)
    model.assign = pyo.Var(model.neighborhoods, model.candidates, domain=pyo.Binary)

    def total_cost_rule(m):
        fixed = sum(fixed_cost[j] * m.open_wh[j] for j in m.candidates)
        delivery = sum(
            distance_cost[i][j] * m.assign[i, j]
            for i in m.neighborhoods
            for j in m.candidates
        )
        return fixed + delivery

    model.obj = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    def serve_exactly_one(m, i):
        return sum(m.assign[i, j] for j in m.candidates) == 1

    model.serve = pyo.Constraint(model.neighborhoods, rule=serve_exactly_one)

    def link_open(m, i, j):
        return m.assign[i, j] <= m.open_wh[j]

    model.link = pyo.Constraint(model.neighborhoods, model.candidates, rule=link_open)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    teams = range(1, 15)
    model.x = pyo.Var(teams, domain=pyo.Binary)
    costs = {i: params[f"team_cost_{i}"] for i in teams}

    def obj_rule(mdl):
        return sum(costs[i] * mdl.x[i] for i in teams)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    groups = [
        ([4, 5, 9, 12, 13, 14], params["coverage_req_1"]),
        ([4, 5, 8], params["coverage_req_2"]),
        ([1, 4, 8, 10, 12], params["coverage_req_3"]),
        ([3, 7, 8, 11, 12, 14], params["coverage_req_4"]),
        ([4, 5, 9, 14], params["coverage_req_5"]),
        ([4, 5, 9, 10, 11, 12, 13], params["coverage_req_6"]),
        ([2, 4, 6, 7, 11], params["coverage_req_7"]),
        ([1, 4, 6, 7, 11, 12], params["coverage_req_8"]),
        ([1, 3, 5, 6, 7, 12], params["coverage_req_9"]),
        ([1, 7, 8, 9, 10, 13], params["coverage_req_10"]),
        ([1, 5, 7, 10, 13, 14], params["coverage_req_11"]),
        ([1, 2, 8, 10, 12, 13, 14], params["coverage_req_12"]),
        ([4, 5, 6, 7, 8, 11], params["coverage_req_13"]),
        ([1, 3, 6, 7, 10], params["coverage_req_14"]),
        ([3, 4, 9, 12, 13, 14], params["coverage_req_15"]),
        ([1, 2, 3, 8, 10, 11], params["coverage_req_16"]),
        ([1, 2, 3, 4, 13], params["coverage_req_17"]),
        ([1, 2, 3, 7, 12, 14], params["coverage_req_18"]),
        ([1, 2, 3, 5, 7, 9, 12], params["coverage_req_19"]),
    ]

    def cover_rule(mdl, k):
        group, req = groups[k]
        return sum(mdl.x[i] for i in group) >= req

    model.cover = pyo.Constraint(range(len(groups)), rule=cover_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}
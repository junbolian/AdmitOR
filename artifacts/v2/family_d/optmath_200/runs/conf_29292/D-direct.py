import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    component_cost = params["component_cost"]
    coverage_requirement = params["coverage_requirement"]
    num_components = params["num_components"]
    num_elements = params["num_elements"]

    model = pyo.ConcreteModel()
    model.comp_set = pyo.RangeSet(0, num_components - 1)
    model.elem_set = pyo.RangeSet(0, num_elements - 1)
    model.select = pyo.Var(model.comp_set, domain=pyo.Binary)

    coverage = [
        [0, 5, 7, 12],
        [4, 10, 12, 14],
        [1, 2, 4, 5, 6, 8],
        [1, 2, 6, 7, 10],
        [0, 3, 9, 10, 11],
        [0, 2, 5, 6, 8, 10, 12],
        [1, 3, 12],
        [8, 12, 13],
        [2, 3, 5, 8, 12],
        [2, 6, 11, 12],
        [3, 9, 11, 12, 13],
        [3, 7, 11],
        [0, 1, 4, 14],
        [0, 1, 3, 9, 12],
    ]

    def objective_rule(mdl):
        return sum(component_cost[i] * mdl.select[i] for i in mdl.comp_set)

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def coverage_rule(mdl, j):
        return sum(mdl.select[i] for i in coverage[j]) >= coverage_requirement[j]

    model.coverage_con = pyo.Constraint(model.elem_set, rule=coverage_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}

    return {"objective": obj_val, "status": "optimal"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = len(cost_matrix)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.J = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost_matrix[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_harvester_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) == 1

    model.assign_harvester = pyo.Constraint(model.I, rule=assign_harvester_rule)

    def assign_field_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) == 1

    model.assign_field = pyo.Constraint(model.J, rule=assign_field_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
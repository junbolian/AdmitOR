import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = 5
    model = pyo.ConcreteModel()
    model.developers = pyo.RangeSet(0, n - 1)
    model.modules = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.developers, model.modules, domain=pyo.Binary)

    def total_cost(mdl):
        return sum(
            cost_matrix[d][mod] * mdl.assign[d, mod]
            for d in mdl.developers
            for mod in mdl.modules
        )

    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def one_module_per_dev(mdl, d):
        return sum(mdl.assign[d, mod] for mod in mdl.modules) == 1

    model.dev_constraint = pyo.Constraint(model.developers, rule=one_module_per_dev)

    def one_dev_per_module(mdl, mod):
        return sum(mdl.assign[d, mod] for d in mdl.developers) == 1

    model.mod_constraint = pyo.Constraint(model.modules, rule=one_dev_per_module)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "solve failed"}
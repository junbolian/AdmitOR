import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weights = params["weights"]
    num_facilities = params["num_facilities"]

    model = pyo.ConcreteModel()
    nodes = list(range(5))
    pair_list = [(i, j) for i in nodes for j in nodes if i != j]

    model.x = pyo.Var(nodes, within=pyo.Binary)
    model.y = pyo.Var(pair_list, within=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(weights[i][j] * model.y[i, j] for (i, j) in pair_list),
        sense=pyo.maximize,
    )

    model.cardinality = pyo.Constraint(
        expr=sum(model.x[i] for i in nodes) == num_facilities
    )

    def link_le_i(mod, i, j):
        return mod.y[i, j] <= mod.x[i]

    def link_le_j(mod, i, j):
        return mod.y[i, j] <= mod.x[j]

    def link_ge(mod, i, j):
        return mod.y[i, j] >= mod.x[i] + mod.x[j] - 1

    model.link_le_i = pyo.Constraint(pair_list, rule=link_le_i)
    model.link_le_j = pyo.Constraint(pair_list, rule=link_le_j)
    model.link_ge = pyo.Constraint(pair_list, rule=link_ge)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
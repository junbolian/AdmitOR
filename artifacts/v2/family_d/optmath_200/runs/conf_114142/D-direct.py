import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    disp_weights = params["dispersion_weights"]
    n_fac = params["total_facilities"]
    nodes = [0, 1, 2, 3, 4]
    pair_list = [(i, j) for i in nodes for j in nodes if i != j]
    weight_map = {pair_list[k]: disp_weights[k] for k in range(len(pair_list))}

    model = pyo.ConcreteModel()
    model.nodes = pyo.Set(initialize=nodes)
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.x = pyo.Var(model.nodes, domain=pyo.Binary)
    model.y = pyo.Var(model.pairs, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(weight_map[i, j] * model.y[i, j] for i, j in model.pairs),
        sense=pyo.maximize,
    )

    model.facility_count = pyo.Constraint(
        expr=sum(model.x[i] for i in model.nodes) == n_fac
    )

    def upper_i_rule(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[i]

    model.upper_i = pyo.Constraint(model.pairs, rule=upper_i_rule)

    def upper_j_rule(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[j]

    model.upper_j = pyo.Constraint(model.pairs, rule=upper_j_rule)

    def lower_rule(mdl, i, j):
        return mdl.y[i, j] >= mdl.x[i] + mdl.x[j] - 1

    model.lower = pyo.Constraint(model.pairs, rule=lower_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
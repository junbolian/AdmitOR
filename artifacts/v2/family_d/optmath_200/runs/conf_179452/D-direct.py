import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    weights = params["dispersion_weights"]
    num_sel = params["num_facilities_selected"]
    model = pyo.ConcreteModel()
    locs = [0, 1, 2, 3, 4]
    model.select = pyo.Var(locs, domain=pyo.Binary)
    pair_list = [(i, j) for i in locs for j in locs if i != j]
    model.both = pyo.Var(pair_list, domain=pyo.Binary)
    model.total_dispersion = pyo.Objective(
        expr=sum(weights[i][j] * model.both[i, j] for i, j in pair_list),
        sense=pyo.maximize,
    )
    model.cardinality = pyo.Constraint(
        expr=sum(model.select[i] for i in locs) == num_sel
    )

    def ub1_rule(m, i, j):
        return m.both[i, j] <= m.select[i]

    model.both_ub1 = pyo.Constraint(pair_list, rule=ub1_rule)

    def ub2_rule(m, i, j):
        return m.both[i, j] <= m.select[j]

    model.both_ub2 = pyo.Constraint(pair_list, rule=ub2_rule)

    def lb_rule(m, i, j):
        return m.both[i, j] >= m.select[i] + m.select[j] - 1

    model.both_lb = pyo.Constraint(pair_list, rule=lb_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_dispersion))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "failed"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    w_list = params["weights"]
    w = {}
    k = 0
    for i in range(5):
        for j in range(5):
            if i != j:
                w[(i, j)] = w_list[k]
                k += 1
    model = pyo.ConcreteModel()
    nodes = range(5)
    model.x = pyo.Var(nodes, domain=pyo.Binary)
    pair_list = [(i, j) for i in nodes for j in nodes if i < j]
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.y = pyo.Var(model.pairs, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(w[(i, j)] * model.y[i, j] for i, j in pair_list),
        sense=pyo.maximize
    )
    model.exactly_three = pyo.Constraint(expr=sum(model.x[i] for i in nodes) == 3)
    def ub_i_rule(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[i]
    model.ub_i = pyo.Constraint(model.pairs, rule=ub_i_rule)
    def ub_j_rule(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[j]
    model.ub_j = pyo.Constraint(model.pairs, rule=ub_j_rule)
    def lb_rule(mdl, i, j):
        return mdl.y[i, j] >= mdl.x[i] + mdl.x[j] - 1
    model.lb = pyo.Constraint(model.pairs, rule=lb_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}
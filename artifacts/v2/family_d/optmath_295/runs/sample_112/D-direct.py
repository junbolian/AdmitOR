import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distances = params["distances"]
    num_selected = params["num_selected"]
    num_nodes = params["num_nodes"]
    pair_list = [(i, j) for i in range(num_nodes) for j in range(num_nodes) if i != j]
    dist = {pair_list[k]: distances[k] for k in range(len(pair_list))}
    model = pyo.ConcreteModel()
    model.nodes = pyo.RangeSet(0, num_nodes - 1)
    model.x = pyo.Var(model.nodes, domain=pyo.Binary)
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.y = pyo.Var(model.pairs, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(dist[i, j] * mdl.y[i, j] for i, j in mdl.pairs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def select_con(mdl):
        return sum(mdl.x[i] for i in mdl.nodes) == num_selected

    model.exact_select = pyo.Constraint(rule=select_con)

    def ub_i(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[i]

    model.y_ub_i = pyo.Constraint(model.pairs, rule=ub_i)

    def ub_j(mdl, i, j):
        return mdl.y[i, j] <= mdl.x[j]

    model.y_ub_j = pyo.Constraint(model.pairs, rule=ub_j)

    def lb_rule(mdl, i, j):
        return mdl.y[i, j] >= mdl.x[i] + mdl.x[j] - 1

    model.y_lb = pyo.Constraint(model.pairs, rule=lb_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "solve failed"}
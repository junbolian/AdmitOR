import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coordinates = params["coordinates"]
    lbs = params["lower_bounds"]
    ubs = params["upper_bounds"]
    costs = params["costs"]
    arc_list = [
        (0, 1), (0, 3), (0, 6),
        (1, 0), (1, 2), (1, 3), (1, 6),
        (2, 1), (2, 3),
        (3, 2), (3, 4),
        (4, 2), (4, 3), (4, 5),
        (5, 4), (5, 6),
        (6, 0), (6, 5)
    ]
    nodes = list(range(7))
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arc_list, dimen=2)
    model.flow = pyo.Var(model.arcs, domain=pyo.Reals)
    for idx, arc in enumerate(arc_list):
        model.flow[arc].setlb(lbs[idx])
        model.flow[arc].setub(ubs[idx])
    def obj_rule(mdl):
        return sum(mdl.flow[arc_list[k]] * costs[k] for k in range(len(arc_list)))
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def balance_rule(mdl, n):
        inflow = sum(mdl.flow[i, n] for i in nodes if (i, n) in mdl.arcs)
        outflow = sum(mdl.flow[n, j] for j in nodes if (n, j) in mdl.arcs)
        return inflow == outflow
    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
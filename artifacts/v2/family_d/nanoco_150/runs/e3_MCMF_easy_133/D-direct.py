import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arc_capacity = params["arc_capacity"]
    arc_cost = params["arc_cost"]
    arcs = [
        (0, 1), (0, 2), (0, 3), (0, 7),
        (1, 2), (1, 5),
        (2, 3), (2, 5), (2, 6),
        (3, 4), (3, 5),
        (4, 5), (4, 6), (4, 7),
        (5, 6), (5, 7),
        (6, 7)
    ]
    n = len(arcs)
    nodes = range(8)

    # Phase 1: maximum flow
    mf_model = pyo.ConcreteModel()
    mf_model.x = pyo.Var(range(n), domain=pyo.NonNegativeReals)
    mf_model.F = pyo.Var(domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i):
        return mdl.x[i] <= arc_capacity[i]
    mf_model.capacity = pyo.Constraint(range(n), rule=cap_rule)

    def balance_rule(mdl, node):
        inflow = sum(mdl.x[i] for i in range(n) if arcs[i][1] == node)
        outflow = sum(mdl.x[i] for i in range(n) if arcs[i][0] == node)
        if node == 0:
            return outflow - inflow == mdl.F
        elif node == 7:
            return inflow - outflow == mdl.F
        else:
            return inflow - outflow == 0
    mf_model.balance = pyo.Constraint(nodes, rule=balance_rule)
    mf_model.obj = pyo.Objective(expr=mf_model.F, sense=pyo.maximize)
    Highs().solve(mf_model)
    try:
        max_flow = float(pyo.value(mf_model.obj))
    except:
        return {"objective": None, "status": "infeasible"}

    # Phase 2: minimum cost among maximum-flow solutions
    model = pyo.ConcreteModel()
    model.x = pyo.Var(range(n), domain=pyo.NonNegativeReals)

    def cap_rule2(mdl, i):
        return mdl.x[i] <= arc_capacity[i]
    model.capacity = pyo.Constraint(range(n), rule=cap_rule2)

    def balance_rule2(mdl, node):
        inflow = sum(mdl.x[i] for i in range(n) if arcs[i][1] == node)
        outflow = sum(mdl.x[i] for i in range(n) if arcs[i][0] == node)
        if node == 0:
            return outflow - inflow == max_flow
        elif node == 7:
            return inflow - outflow == max_flow
        else:
            return inflow - outflow == 0
    model.balance = pyo.Constraint(nodes, rule=balance_rule2)
    model.obj = pyo.Objective(
        expr=sum(arc_cost[i] * model.x[i] for i in range(n)),
        sense=pyo.minimize
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    arc_capacity = params["arc_capacity"]
    arc_cost = params["arc_cost"]

    model = pyo.ConcreteModel()

    S = [0, 1, 2]
    D = [3, 4, 5, 6]
    arcs = [(i, j) for i in S for j in D]

    cap = {}
    cost = {}
    for idx, (i, j) in enumerate(arcs):
        cap[i, j] = arc_capacity[idx]
        cost[i, j] = arc_cost[idx]

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def capacity_rule(mdl, i, j):
        return mdl.flow[i, j] <= cap[i, j]
    model.capacity_con = pyo.Constraint(arcs, rule=capacity_rule)

    def supply_balance(mdl, i):
        return sum(mdl.flow[i, j] for j in D) == supply[S.index(i)]
    model.supply_con = pyo.Constraint(S, rule=supply_balance)

    def demand_balance(mdl, j):
        return sum(mdl.flow[i, j] for i in S) == demand[D.index(j)]
    model.demand_con = pyo.Constraint(D, rule=demand_balance)

    model.objective = pyo.Objective(
        expr=sum(cost[i, j] * model.flow[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or solver failed"}
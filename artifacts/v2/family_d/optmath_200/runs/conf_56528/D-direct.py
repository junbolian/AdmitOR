import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply_node0"]
    demand = params["demand_node6"]
    cost = params["cost_matrix"]
    nodes = range(7)
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)

    def balance_rule(mdl, i):
        inflow = sum(mdl.x[j, i] for j in nodes if j != i)
        outflow = sum(mdl.x[i, j] for j in nodes if j != i)
        if i == 0:
            return inflow - outflow == -supply
        elif i == 6:
            return inflow - outflow == demand
        else:
            return inflow - outflow == 0

    model.balance = pyo.Constraint(nodes, rule=balance_rule)
    model.total_cost = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply_node0"]
    demand = params["demand_node7"]
    route_costs = params["route_costs"]

    nodes = list(range(8))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    cost = {arcs[k]: route_costs[k] for k in range(len(arcs))}

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)

    def obj_rule(m):
        return sum(cost[a] * m.x[a] for a in arcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, n):
        inflow = sum(m.x[i, n] for i in nodes if i != n)
        outflow = sum(m.x[n, j] for j in nodes if j != n)
        if n == 0:
            return outflow - inflow == supply
        elif n == 7:
            return inflow - outflow == demand
        else:
            return inflow - outflow == 0

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
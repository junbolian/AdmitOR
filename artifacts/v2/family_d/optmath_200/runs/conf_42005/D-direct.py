import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    net_supply = params["net_supply"]
    cost = params["cost"]
    capacity = params["capacity"]
    n = params["num_cities"]

    model = pyo.ConcreteModel()
    arcs = [(i, j) for i in range(n) for j in range(n) if i != j]
    cost_map = {arcs[k]: cost[k] for k in range(len(arcs))}
    cap_map = {arcs[k]: capacity[k] for k in range(len(arcs))}

    def flow_bounds(m, i, j):
        return (0, cap_map[(i, j)])

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals, bounds=flow_bounds)

    def obj_rule(m):
        return sum(cost_map[(i, j)] * m.flow[i, j] for (i, j) in arcs)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, i):
        outflow = sum(m.flow[i, j] for j in range(n) if j != i)
        inflow = sum(m.flow[j, i] for j in range(n) if j != i)
        return outflow - inflow == net_supply[i]

    model.balance = pyo.Constraint(range(n), rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
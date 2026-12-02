import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    net_supply = params["net_supply"]
    cost = params["cost"]
    capacity = params["capacity"]
    n = len(net_supply)
    cities = range(n)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.arcs, within=pyo.NonNegativeReals)

    def capacity_rule(m, i, j):
        return m.x[i, j] <= capacity[i][j]
    model.capacity_limit = pyo.Constraint(model.arcs, rule=capacity_rule)

    def flow_balance(m, k):
        inflow = pyo.quicksum(m.x[i, k] for i in cities if i != k)
        outflow = pyo.quicksum(m.x[k, j] for j in cities if j != k)
        return inflow - outflow == -net_supply[k]
    model.balance = pyo.Constraint(cities, rule=flow_balance)

    model.total_cost = pyo.Objective(
        expr=pyo.quicksum(cost[i][j] * model.x[i, j] for i, j in arcs),
        sense=pyo.minimize
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
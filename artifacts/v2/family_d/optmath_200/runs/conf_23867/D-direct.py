import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = range(7)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    b = params["net_supply"]
    cost = {(i, j): params[f"cost_{i}_{j}"] for i, j in arcs}
    cap = {(i, j): params[f"cap_{i}_{j}"] for i, j in arcs}

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(cost[i, j] * mdl.flow[i, j] for i, j in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mdl, i):
        outflow = sum(mdl.flow[i, j] for j in cities if j != i)
        inflow = sum(mdl.flow[j, i] for j in cities if j != i)
        return outflow - inflow == b[i]
    model.balance = pyo.Constraint(cities, rule=balance_rule)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= cap[i, j]
    model.capacity = pyo.Constraint(arcs, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}
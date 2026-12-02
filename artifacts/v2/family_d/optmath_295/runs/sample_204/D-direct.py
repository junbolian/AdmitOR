import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3, 4, 5]
    b = {
        0: params["supply_0"],
        1: params["supply_1"],
        2: -params["demand_2"],
        3: -params["demand_3"],
        4: -params["demand_4"],
        5: -params["demand_5"],
    }
    arcs = [(i, j) for i in cities for j in cities if i != j]
    cost = {(i, j): params[f"cost_{i}_to_{j}"] for i, j in arcs}
    cap = {(i, j): params[f"cap_{i}_to_{j}"] for i, j in arcs}

    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= cap[i, j]
    model.cap_con = pyo.Constraint(arcs, rule=cap_rule)

    def balance_rule(mdl, i):
        outflow = sum(mdl.flow[i, j] for j in cities if j != i)
        inflow = sum(mdl.flow[j, i] for j in cities if j != i)
        return outflow - inflow == b[i]
    model.balance = pyo.Constraint(cities, rule=balance_rule)

    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.flow[i, j] for i, j in arcs),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
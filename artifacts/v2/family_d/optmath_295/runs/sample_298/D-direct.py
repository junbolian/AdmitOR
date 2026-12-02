import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    arcs = [(0, j) for j in range(1, 10)] + [(1, j) for j in [0, 2, 3, 4, 5, 6, 7, 8, 9]]
    costs = {}
    for j in range(1, 10):
        costs[(0, j)] = params[f"cost_0_{j}"]
    for j in [0, 2, 3, 4, 5, 6, 7, 8, 9]:
        costs[(1, j)] = params[f"cost_1_{j}"]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.total_cost = pyo.Objective(
        expr=sum(costs[arc] * model.x[arc] for arc in arcs),
        sense=pyo.minimize
    )
    model.supply_con = pyo.Constraint(
        expr=sum(model.x[(0, j)] for j in range(1, 10)) == params["supply_node0"]
    )
    model.demand_con = pyo.Constraint(
        expr=model.x[(0, 9)] + model.x[(1, 9)] == params["demand_node9"]
    )
    def cons_rule(m, k):
        if k == 1:
            return m.x[(0, 1)] == sum(m.x[(1, j)] for j in [0, 2, 3, 4, 5, 6, 7, 8, 9])
        else:
            return m.x[(0, k)] + m.x[(1, k)] == 0
    model.conservation = pyo.Constraint(range(1, 9), rule=cons_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
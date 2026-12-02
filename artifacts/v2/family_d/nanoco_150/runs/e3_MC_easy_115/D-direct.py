import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    cost = params["cost"]
    edge_list = [(0, 1), (0, 2), (0, 6), (0, 8), (1, 2), (1, 5), (2, 3), (2, 6), (3, 4), (4, 5), (5, 6), (6, 7), (6, 8), (7, 8)]
    cap = {edge_list[i]: capacity[i] for i in range(len(edge_list))}
    model = pyo.ConcreteModel()
    model.EDGES = pyo.Set(initialize=edge_list, dimen=2)
    model.flow = pyo.Var(model.EDGES, domain=pyo.NonNegativeReals)

    def cap_rule(m, i, j):
        return m.flow[i, j] <= cap[i, j]

    model.capacity_con = pyo.Constraint(model.EDGES, rule=cap_rule)
    intermediates = [1, 2, 3, 4, 5, 6, 7]

    def balance_rule(m, n):
        inflow = sum(m.flow[i, j] for (i, j) in edge_list if j == n)
        outflow = sum(m.flow[i, j] for (i, j) in edge_list if i == n)
        return inflow == outflow

    model.balance = pyo.Constraint(intermediates, rule=balance_rule)

    def total_flow(m):
        return sum(m.flow[i, j] for (i, j) in edge_list if i == 0)

    model.objective = pyo.Objective(rule=total_flow, sense=pyo.maximize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
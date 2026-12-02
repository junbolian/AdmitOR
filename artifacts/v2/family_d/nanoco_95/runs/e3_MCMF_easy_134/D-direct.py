import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arcs = [(0, 1), (1, 2), (1, 4), (1, 5), (1, 7), (2, 3), (3, 4), (4, 5), (4, 8), (4, 9), (5, 6), (5, 7), (6, 7), (7, 8), (8, 9)]
    cap = {
        (0, 1): params["capacity_0_1"],
        (1, 2): params["capacity_1_2"],
        (1, 4): params["capacity_1_4"],
        (1, 5): params["capacity_1_5"],
        (1, 7): params["capacity_1_7"],
        (2, 3): params["capacity_2_3"],
        (3, 4): params["capacity_3_4"],
        (4, 5): params["capacity_4_5"],
        (4, 8): params["capacity_4_8"],
        (4, 9): params["capacity_4_9"],
        (5, 6): params["capacity_5_6"],
        (5, 7): params["capacity_5_7"],
        (6, 7): params["capacity_6_7"],
        (7, 8): params["capacity_7_8"],
        (8, 9): params["capacity_8_9"],
    }
    cst = {
        (0, 1): params["cost_0_1"],
        (1, 2): params["cost_1_2"],
        (1, 4): params["cost_1_4"],
        (1, 5): params["cost_1_5"],
        (1, 7): params["cost_1_7"],
        (2, 3): params["cost_2_3"],
        (3, 4): params["cost_3_4"],
        (4, 5): params["cost_4_5"],
        (4, 8): params["cost_4_8"],
        (4, 9): params["cost_4_9"],
        (5, 6): params["cost_5_6"],
        (5, 7): params["cost_5_7"],
        (6, 7): params["cost_6_7"],
        (7, 8): params["cost_7_8"],
        (8, 9): params["cost_8_9"],
    }

    def cap_rule(mod, i, j):
        return mod.flow[i, j] <= cap[(i, j)]

    def bal_rule(mod, n):
        inflow = sum(mod.flow[i, j] for (i, j) in arcs if j == n)
        outflow = sum(mod.flow[i, j] for (i, j) in arcs if i == n)
        if n == 0:
            return outflow - inflow == mod.total_flow
        elif n == 9:
            return inflow - outflow == mod.total_flow
        else:
            return inflow - outflow == 0

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    model.total_flow = pyo.Var(domain=pyo.NonNegativeReals)
    model.capacity_con = pyo.Constraint(arcs, rule=cap_rule)
    model.balance_con = pyo.Constraint(list(range(10)), rule=bal_rule)
    model.obj = pyo.Objective(expr=model.total_flow, sense=pyo.maximize)
    Highs().solve(model)
    try:
        max_flow_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "failed"}

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(arcs, domain=pyo.NonNegativeReals)
    model.total_flow = pyo.Var(domain=pyo.NonNegativeReals)
    model.capacity_con = pyo.Constraint(arcs, rule=cap_rule)
    model.balance_con = pyo.Constraint(list(range(10)), rule=bal_rule)
    model.maxflow_con = pyo.Constraint(expr=model.total_flow == max_flow_val)
    model.obj = pyo.Objective(expr=sum(cst[a] * model.flow[a] for a in arcs), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}
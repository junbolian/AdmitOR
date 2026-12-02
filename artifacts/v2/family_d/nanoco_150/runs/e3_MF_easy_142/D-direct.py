import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cap = {
        (0, 1): params["capacity_0_1"],
        (0, 6): params["capacity_0_6"],
        (0, 8): params["capacity_0_8"],
        (1, 2): params["capacity_1_2"],
        (2, 3): params["capacity_2_3"],
        (2, 7): params["capacity_2_7"],
        (3, 4): params["capacity_3_4"],
        (4, 5): params["capacity_4_5"],
        (4, 7): params["capacity_4_7"],
        (4, 8): params["capacity_4_8"],
        (5, 6): params["capacity_5_6"],
        (6, 7): params["capacity_6_7"],
        (6, 8): params["capacity_6_8"],
        (7, 8): params["capacity_7_8"],
        (8, 9): params["capacity_8_9"],
    }
    _lat = {
        (0, 1): params["latency_0_1"],
        (0, 6): params["latency_0_6"],
        (0, 8): params["latency_0_8"],
        (1, 2): params["latency_1_2"],
        (2, 3): params["latency_2_3"],
        (2, 7): params["latency_2_7"],
        (3, 4): params["latency_3_4"],
        (4, 5): params["latency_4_5"],
        (4, 7): params["latency_4_7"],
        (4, 8): params["latency_4_8"],
        (5, 6): params["latency_5_6"],
        (6, 7): params["latency_6_7"],
        (6, 8): params["latency_6_8"],
        (7, 8): params["latency_7_8"],
        (8, 9): params["latency_8_9"],
    }

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=list(cap.keys()), dimen=2)
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= cap[i, j]
    model.capacity_con = pyo.Constraint(model.arcs, rule=cap_rule)

    intermediates = [1, 2, 3, 4, 5, 6, 7, 8]
    def balance_rule(mdl, n):
        inflow = sum(mdl.flow[i, j] for i, j in mdl.arcs if j == n)
        outflow = sum(mdl.flow[i, j] for i, j in mdl.arcs if i == n)
        return inflow == outflow
    model.balance_con = pyo.Constraint(intermediates, rule=balance_rule)

    def obj_rule(mdl):
        return sum(mdl.flow[i, j] for i, j in mdl.arcs if i == 0)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
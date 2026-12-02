import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.commodities = pyo.Set(initialize=[1, 2])
    model.nodes = pyo.Set(initialize=[0, 1, 2, 3])
    all_arcs_list = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 0), (2, 1), (3, 1), (3, 2)]
    model.arcs = pyo.Set(initialize=all_arcs_list, dimen=2)
    cap_arcs_list = [(0, 3), (1, 2), (1, 3), (2, 0), (2, 1), (3, 1), (3, 2)]
    model.cap_arcs = pyo.Set(initialize=cap_arcs_list, dimen=2)

    trans_cost = {(c, i, j): 0.0 for c in [1, 2] for (i, j) in all_arcs_list}
    trans_cost[1, 0, 3] = params["transport_cost_c1_0_3"]
    trans_cost[1, 0, 1] = params["transport_cost_c1_0_1"]
    trans_cost[1, 0, 2] = params["transport_cost_c1_0_2"]
    trans_cost[2, 1, 2] = params["transport_cost_c2_1_2"]
    trans_cost[2, 1, 3] = params["transport_cost_c2_1_3"]

    install_cost = {
        (0, 3): params["install_cost_0_3"],
        (1, 2): params["install_cost_1_2"],
        (1, 3): params["install_cost_1_3"],
        (2, 0): params["install_cost_2_0"],
        (2, 1): params["install_cost_2_1"],
        (3, 1): params["install_cost_3_1"],
        (3, 2): params["install_cost_3_2"],
    }
    capacity = {
        (0, 3): params["capacity_0_3"],
        (1, 2): params["capacity_1_2"],
        (1, 3): params["capacity_1_3"],
        (2, 0): params["capacity_2_0"],
        (2, 1): params["capacity_2_1"],
        (3, 1): params["capacity_3_1"],
        (3, 2): params["capacity_3_2"],
    }

    model.flow = pyo.Var(model.commodities, model.arcs, bounds=(0, 1))
    model.num_fac = pyo.Var(model.cap_arcs, domain=pyo.NonNegativeIntegers)

    def obj_rule(m):
        trans = sum(trans_cost[c, i, j] * m.flow[c, i, j] for c in m.commodities for i, j in m.arcs)
        inst = sum(install_cost[i, j] * m.num_fac[i, j] for i, j in m.cap_arcs)
        return trans + inst

    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(m, c, n):
        outflow = sum(m.flow[c, i, j] for i, j in m.arcs if i == n)
        inflow = sum(m.flow[c, i, j] for i, j in m.arcs if j == n)
        b = 0.0
        if c == 1 and n == 0:
            b = 1.0
        elif c == 1 and n == 3:
            b = -1.0
        elif c == 2 and n == 1:
            b = 1.0
        elif c == 2 and n == 2:
            b = -1.0
        return outflow - inflow == b

    model.balance = pyo.Constraint(model.commodities, model.nodes, rule=balance_rule)

    def cap_rule(m, i, j):
        total_f = sum(m.flow[c, i, j] for c in m.commodities)
        return total_f <= capacity[i, j] * m.num_fac[i, j]

    model.cap_constr = pyo.Constraint(model.cap_arcs, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
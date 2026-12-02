import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cap = {}
    cap[(0, 1)] = cap[(1, 0)] = params["arc_capacity_01_10"]
    cap[(0, 5)] = cap[(5, 0)] = params["arc_capacity_05_50"]
    cap[(0, 7)] = cap[(7, 0)] = params["arc_capacity_07_70"]
    cap[(0, 8)] = cap[(8, 0)] = params["arc_capacity_08_80"]
    cap[(0, 9)] = cap[(9, 0)] = params["arc_capacity_09_90"]
    cap[(1, 2)] = cap[(2, 1)] = params["arc_capacity_12_21"]
    cap[(2, 3)] = cap[(3, 2)] = params["arc_capacity_23_32"]
    cap[(2, 9)] = cap[(9, 2)] = params["arc_capacity_29_92"]
    cap[(3, 4)] = cap[(4, 3)] = params["arc_capacity_34_43"]
    cap[(4, 5)] = cap[(5, 4)] = params["arc_capacity_45_54"]
    cap[(5, 6)] = cap[(6, 5)] = params["arc_capacity_56_65"]
    cap[(6, 7)] = cap[(7, 6)] = params["arc_capacity_67_76"]
    cap[(6, 9)] = cap[(9, 6)] = params["arc_capacity_69_96"]
    cap[(7, 8)] = cap[(8, 7)] = params["arc_capacity_78_87"]
    cap[(8, 9)] = cap[(9, 8)] = params["arc_capacity_89_98"]

    cost = {}
    cost[(0, 1)] = cost[(1, 0)] = params["unit_cost_01_10"]
    cost[(0, 5)] = cost[(5, 0)] = params["unit_cost_05_50"]
    cost[(0, 7)] = cost[(7, 0)] = params["unit_cost_07_70"]
    cost[(0, 8)] = cost[(8, 0)] = params["unit_cost_08_80"]
    cost[(0, 9)] = cost[(9, 0)] = params["unit_cost_09_90"]
    cost[(1, 2)] = cost[(2, 1)] = params["unit_cost_12_21"]
    cost[(2, 3)] = cost[(3, 2)] = params["unit_cost_23_32"]
    cost[(2, 9)] = cost[(9, 2)] = params["unit_cost_29_92"]
    cost[(3, 4)] = cost[(4, 3)] = params["unit_cost_34_43"]
    cost[(4, 5)] = cost[(5, 4)] = params["unit_cost_45_54"]
    cost[(5, 6)] = cost[(6, 5)] = params["unit_cost_56_65"]
    cost[(6, 7)] = cost[(7, 6)] = params["unit_cost_67_76"]
    cost[(6, 9)] = cost[(9, 6)] = params["unit_cost_69_96"]
    cost[(7, 8)] = cost[(8, 7)] = params["unit_cost_78_87"]
    cost[(8, 9)] = cost[(9, 8)] = params["unit_cost_89_98"]

    d1 = params["demand_flow1_5_to_4"]
    d2 = params["demand_flow2_3_to_0"]

    source = {1: 5, 2: 3}
    sink = {1: 4, 2: 0}
    demand = {1: d1, 2: d2}

    model = pyo.ConcreteModel()
    model.nodes = pyo.RangeSet(0, 9)
    model.commodities = pyo.Set(initialize=[1, 2])
    model.arcs = pyo.Set(initialize=list(cap.keys()), dimen=2)

    model.flow = pyo.Var(model.commodities, model.arcs, domain=pyo.NonNegativeReals)
    model.theta = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.theta, sense=pyo.minimize)

    def util_rule(mdl, u, v):
        return sum(mdl.flow[k, u, v] for k in mdl.commodities) <= mdl.theta * cap[(u, v)]

    model.util_con = pyo.Constraint(model.arcs, rule=util_rule)

    def cap_rule(mdl, u, v):
        return sum(mdl.flow[k, u, v] for k in mdl.commodities) <= cap[(u, v)]

    model.cap_con = pyo.Constraint(model.arcs, rule=cap_rule)

    def balance_rule(mdl, k, n):
        outflow = sum(mdl.flow[k, u, v] for u, v in mdl.arcs if u == n)
        inflow = sum(mdl.flow[k, u, v] for u, v in mdl.arcs if v == n)
        if n == source[k]:
            return outflow - inflow == demand[k]
        elif n == sink[k]:
            return outflow - inflow == -demand[k]
        else:
            return outflow - inflow == 0

    model.balance = pyo.Constraint(model.commodities, model.nodes, rule=balance_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
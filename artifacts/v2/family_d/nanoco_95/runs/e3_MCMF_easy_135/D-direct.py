import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n_nodes = params["num_nodes"]
    n_arcs = params["num_arcs"]
    x_coords = params["node_coords_x"]
    y_coords = params["node_coords_y"]
    capacities = {
        (0, 1): params["capacity_0_1"],
        (0, 2): params["capacity_0_2"],
        (0, 6): params["capacity_0_6"],
        (0, 8): params["capacity_0_8"],
        (1, 2): params["capacity_1_2"],
        (1, 5): params["capacity_1_5"],
        (2, 3): params["capacity_2_3"],
        (2, 6): params["capacity_2_6"],
        (3, 4): params["capacity_3_4"],
        (4, 5): params["capacity_4_5"],
        (5, 6): params["capacity_5_6"],
        (6, 7): params["capacity_6_7"],
        (6, 8): params["capacity_6_8"],
        (7, 8): params["capacity_7_8"],
    }
    costs = {
        (0, 1): params["cost_0_1"],
        (0, 2): params["cost_0_2"],
        (0, 6): params["cost_0_6"],
        (0, 8): params["cost_0_8"],
        (1, 2): params["cost_1_2"],
        (1, 5): params["cost_1_5"],
        (2, 3): params["cost_2_3"],
        (2, 6): params["cost_2_6"],
        (3, 4): params["cost_3_4"],
        (4, 5): params["cost_4_5"],
        (5, 6): params["cost_5_6"],
        (6, 7): params["cost_6_7"],
        (6, 8): params["cost_6_8"],
        (7, 8): params["cost_7_8"],
    }
    arc_list = list(capacities.keys())
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=arc_list, dimen=2)
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)
    model.throughput = pyo.Var(domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= capacities[(i, j)]

    model.capacity_limits = pyo.Constraint(model.arcs, rule=cap_rule)

    def balance_rule(mdl, n):
        inflow = sum(mdl.flow[i, j] for (i, j) in arc_list if j == n)
        outflow = sum(mdl.flow[i, j] for (i, j) in arc_list if i == n)
        if n == 0:
            return outflow - inflow == mdl.throughput
        elif n == n_nodes - 1:
            return inflow - outflow == mdl.throughput
        else:
            return inflow - outflow == 0

    model.flow_balance = pyo.Constraint(range(n_nodes), rule=balance_rule)
    model.obj = pyo.Objective(expr=model.throughput, sense=pyo.maximize)
    Highs().solve(model)
    try:
        max_throughput = float(pyo.value(model.throughput))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    model.max_throughput_con = pyo.Constraint(expr=model.throughput == max_throughput)
    model.obj.deactivate()
    model.cost_objective = pyo.Objective(
        expr=sum(costs[(i, j)] * model.flow[i, j] for (i, j) in arc_list),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.cost_objective))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "optimization failed"}
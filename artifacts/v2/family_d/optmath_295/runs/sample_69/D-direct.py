import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    cost = {
        (0, 1): params["cost_0_1"],
        (0, 2): params["cost_0_2"],
        (0, 3): params["cost_0_3"],
        (1, 0): params["cost_1_0"],
        (1, 2): params["cost_1_2"],
        (1, 3): params["cost_1_3"],
        (2, 0): params["cost_2_0"],
        (2, 1): params["cost_2_1"],
        (2, 3): params["cost_2_3"],
        (3, 0): params["cost_3_0"],
        (3, 1): params["cost_3_1"],
        (3, 2): params["cost_3_2"],
    }
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def depart_rule(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1

    model.depart = pyo.Constraint(cities, rule=depart_rule)

    def arrive_rule(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1

    model.arrive = pyo.Constraint(cities, rule=arrive_rule)

    model.u = pyo.Var(cities, domain=pyo.Reals)
    model.u[0].fix(params["u_city0"])
    for i in (1, 2, 3):
        model.u[i].setlb(params["u_bound_lower"])
        model.u[i].setub(params["u_bound_upper"])

    nondepot = [1, 2, 3]

    def sequence_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        big_m = params["u_bound_upper"] - params["u_bound_lower"] + 1
        rhs = params["u_bound_upper"] - params["u_bound_lower"]
        return m.u[i] - m.u[j] + big_m * m.x[i, j] <= rhs

    model.sequence = pyo.Constraint(nondepot, nondepot, rule=sequence_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
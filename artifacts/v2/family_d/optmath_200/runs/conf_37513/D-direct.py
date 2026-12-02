import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    model.deploy = pyo.Var([0, 1], [0, 1], [0, 1], domain=pyo.NonNegativeIntegers)
    model.idle_start = pyo.Var([0, 1], [0, 1], domain=pyo.NonNegativeIntegers)
    model.initial_idle = pyo.Var([0, 1], [0, 1], domain=pyo.NonNegativeIntegers)

    model.objective = pyo.Objective(
        expr=(
            params["cost_p0_0_1"] * model.deploy[0, 0, 1]
            + params["cost_p0_1_0"] * model.deploy[0, 1, 0]
            + params["cost_p1_0_1"] * model.deploy[1, 0, 1]
            + params["cost_p1_1_0"] * model.deploy[1, 1, 0]
        ),
        sense=pyo.minimize,
    )

    model.bal_p0_l0 = pyo.Constraint(
        expr=model.initial_idle[0, 0] == model.idle_start[0, 0] + model.deploy[0, 0, 1]
    )
    model.bal_p0_l1 = pyo.Constraint(
        expr=model.initial_idle[0, 1] == model.idle_start[0, 1] + model.deploy[0, 1, 0]
    )
    model.bal_p1_l0 = pyo.Constraint(
        expr=model.initial_idle[1, 0] == model.idle_start[1, 0] + model.deploy[1, 0, 1]
    )
    model.bal_p1_l1 = pyo.Constraint(
        expr=model.initial_idle[1, 1] == model.idle_start[1, 1] + model.deploy[1, 1, 0]
    )

    model.avail_p0 = pyo.Constraint(
        expr=model.idle_start[0, 0] + model.idle_start[0, 1] <= params["avail_p0"]
    )
    model.avail_p1 = pyo.Constraint(
        expr=model.idle_start[1, 0] + model.idle_start[1, 1] <= params["avail_p1"]
    )

    model.demand_cover = pyo.Constraint(
        expr=(
            params["capacity_p0"] * model.deploy[0, 1, 0]
            + params["capacity_p1"] * model.deploy[1, 1, 0]
            >= params["demand_1_0"]
        )
    )

    model.no_p0_0_1 = pyo.Constraint(expr=model.deploy[0, 0, 1] == 0)
    model.no_p1_0_1 = pyo.Constraint(expr=model.deploy[1, 0, 1] == 0)
    model.max_p0_1_0 = pyo.Constraint(
        expr=model.deploy[0, 1, 0] <= params["max_deploy_1_0"]
    )
    model.max_p1_1_0 = pyo.Constraint(
        expr=model.deploy[1, 1, 0] <= params["max_deploy_1_0"]
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
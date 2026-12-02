import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    model.x_P0_L0_to_L1 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.x_P0_L1_to_L0 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.x_P1_L0_to_L1 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.x_P1_L1_to_L0 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.idle_P0_L0 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.idle_P0_L1 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.idle_P1_L0 = pyo.Var(domain=pyo.NonNegativeIntegers)
    model.idle_P1_L1 = pyo.Var(domain=pyo.NonNegativeIntegers)

    model.obj = pyo.Objective(
        expr=(
            params["cost_P0_L0_to_L1"] * model.x_P0_L0_to_L1
            + params["cost_P0_L1_to_L0"] * model.x_P0_L1_to_L0
            + params["cost_P1_L0_to_L1"] * model.x_P1_L0_to_L1
            + params["cost_P1_L1_to_L0"] * model.x_P1_L1_to_L0
            + params["cost_idle"] * (
                model.idle_P0_L0 + model.idle_P0_L1
                + model.idle_P1_L0 + model.idle_P1_L1
            )
        ),
        sense=pyo.minimize,
    )

    model.demand = pyo.Constraint(
        expr=(
            params["capacity_P0"] * model.x_P0_L0_to_L1
            + params["capacity_P1"] * model.x_P1_L0_to_L1
            >= params["demand_L0_to_L1_period1"]
        )
    )

    model.route_max_P0_L0_to_L1 = pyo.Constraint(
        expr=model.x_P0_L0_to_L1 <= params["max_route_P0_L0_to_L1"]
    )
    model.route_max_P1_L0_to_L1 = pyo.Constraint(
        expr=model.x_P1_L0_to_L1 <= params["max_route_P1_L0_to_L1"]
    )
    model.route_max_P0_L1_to_L0 = pyo.Constraint(
        expr=model.x_P0_L1_to_L0 <= params["max_route_P0_L1_to_L0"]
    )
    model.route_max_P1_L1_to_L0 = pyo.Constraint(
        expr=model.x_P1_L1_to_L0 <= params["max_route_P1_L1_to_L0"]
    )

    model.fleet_P0 = pyo.Constraint(
        expr=(
            model.idle_P0_L0 + model.x_P0_L0_to_L1
            + model.idle_P0_L1 + model.x_P0_L1_to_L0
            <= params["max_planes_P0"]
        )
    )
    model.fleet_P1 = pyo.Constraint(
        expr=(
            model.idle_P1_L0 + model.x_P1_L0_to_L1
            + model.idle_P1_L1 + model.x_P1_L1_to_L0
            <= params["max_planes_P1"]
        )
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
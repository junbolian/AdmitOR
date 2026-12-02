import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    vehicles = [1, 2, 3, 4, 5, 6]
    costs = {
        1: params["vehicle_cost_1"],
        2: params["vehicle_cost_2"],
        3: params["vehicle_cost_3"],
        4: params["vehicle_cost_4"],
        5: params["vehicle_cost_5"],
        6: params["vehicle_cost_6"],
    }
    model.x = pyo.Var(vehicles, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(costs[i] * model.x[i] for i in vehicles),
        sense=pyo.minimize,
    )
    model.route1 = pyo.Constraint(expr=model.x[6] >= 1)
    model.route2 = pyo.Constraint(expr=model.x[2] + model.x[4] + model.x[6] >= 1)
    model.route3 = pyo.Constraint(expr=model.x[1] + model.x[3] + model.x[4] >= 1)
    model.route4 = pyo.Constraint(expr=model.x[3] >= 1)
    model.route5 = pyo.Constraint(expr=model.x[1] + model.x[5] + model.x[6] >= 1)
    model.route6 = pyo.Constraint(expr=model.x[1] + model.x[4] >= 1)
    model.route7 = pyo.Constraint(expr=model.x[3] + model.x[5] >= 1)
    model.route8 = pyo.Constraint(expr=model.x[4] >= 1)
    model.route9 = pyo.Constraint(expr=model.x[3] + model.x[5] + model.x[6] >= 1)
    model.route10 = pyo.Constraint(expr=model.x[4] + model.x[5] + model.x[6] >= 1)
    model.route11 = pyo.Constraint(expr=model.x[3] + model.x[4] >= 1)
    model.route12 = pyo.Constraint(expr=model.x[1] + model.x[3] + model.x[5] + model.x[6] >= 1)
    model.route13 = pyo.Constraint(expr=model.x[3] + model.x[4] + model.x[6] >= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
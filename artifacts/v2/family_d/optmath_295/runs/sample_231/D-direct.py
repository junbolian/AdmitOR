import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.x1 = pyo.Var(domain=pyo.Binary)
    model.x2 = pyo.Var(domain=pyo.Binary)
    model.x3 = pyo.Var(domain=pyo.Binary)
    model.x4 = pyo.Var(domain=pyo.Binary)
    model.x5 = pyo.Var(domain=pyo.Binary)
    c1 = params["cost_vehicle_1"]
    c2 = params["cost_vehicle_2"]
    c3 = params["cost_vehicle_3"]
    c4 = params["cost_vehicle_4"]
    c5 = params["cost_vehicle_5"]
    model.obj = pyo.Objective(
        expr=c1 * model.x1 + c2 * model.x2 + c3 * model.x3 + c4 * model.x4 + c5 * model.x5,
        sense=pyo.minimize,
    )
    model.cov1 = pyo.Constraint(expr=model.x4 + model.x5 >= 1)
    model.cov2 = pyo.Constraint(expr=model.x4 + model.x5 >= 1)
    model.cov3 = pyo.Constraint(expr=model.x3 >= 1)
    model.cov4 = pyo.Constraint(expr=model.x1 + model.x2 >= 1)
    model.cov5 = pyo.Constraint(expr=model.x1 + model.x2 + model.x4 >= 1)
    model.cov6 = pyo.Constraint(expr=model.x1 + model.x3 + model.x4 >= 1)
    model.cov7 = pyo.Constraint(expr=model.x3 + model.x4 + model.x5 >= 1)
    model.cov8 = pyo.Constraint(expr=model.x3 + model.x4 >= 1)
    model.cov9 = pyo.Constraint(expr=model.x1 + model.x2 + model.x3 >= 1)
    model.cov10 = pyo.Constraint(expr=model.x3 + model.x4 + model.x5 >= 1)
    model.cov11 = pyo.Constraint(expr=model.x3 + model.x5 >= 1)
    model.cov12 = pyo.Constraint(expr=model.x1 >= 1)
    model.cov13 = pyo.Constraint(expr=model.x1 + model.x4 + model.x5 >= 1)
    model.cov14 = pyo.Constraint(expr=model.x3 + model.x4 >= 1)
    model.cov15 = pyo.Constraint(expr=model.x1 + model.x2 + model.x5 >= 1)
    model.cov16 = pyo.Constraint(expr=model.x1 + model.x2 >= 1)
    model.cov17 = pyo.Constraint(expr=model.x2 >= 1)
    model.cov18 = pyo.Constraint(expr=model.x5 >= 1)
    model.cov19 = pyo.Constraint(expr=model.x1 + model.x4 >= 1)
    model.cov20 = pyo.Constraint(expr=model.x2 >= 1)
    model.cov21 = pyo.Constraint(expr=model.x3 + model.x4 + model.x5 >= 1)
    model.cov22 = pyo.Constraint(expr=model.x5 >= 1)
    model.cov23 = pyo.Constraint(expr=model.x1 + model.x4 >= 1)
    model.cov24 = pyo.Constraint(expr=model.x2 + model.x5 >= 1)
    model.cov25 = pyo.Constraint(expr=model.x1 + model.x3 + model.x5 >= 1)
    model.cov26 = pyo.Constraint(expr=model.x1 + model.x2 + model.x3 >= 1)
    model.cov27 = pyo.Constraint(expr=model.x5 >= 1)
    model.cov28 = pyo.Constraint(expr=model.x2 + model.x4 >= 1)
    model.cov29 = pyo.Constraint(expr=model.x1 + model.x3 >= 1)
    model.cov30 = pyo.Constraint(expr=model.x5 >= 1)
    model.cov31 = pyo.Constraint(expr=model.x1 + model.x3 >= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
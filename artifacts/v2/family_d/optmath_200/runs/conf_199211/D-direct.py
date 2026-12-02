import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    areas = [1, 2, 3, 4, 5]
    costs = {
        1: params["cost_area_1"],
        2: params["cost_area_2"],
        3: params["cost_area_3"],
        4: params["cost_area_4"],
        5: params["cost_area_5"],
    }
    model.x = pyo.Var(areas, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(costs[i] * model.x[i] for i in areas), sense=pyo.minimize
    )
    model.cov_e1 = pyo.Constraint(expr=model.x[1] + model.x[2] >= 1)
    model.cov_e2 = pyo.Constraint(expr=model.x[3] + model.x[4] >= 1)
    model.cov_e3 = pyo.Constraint(expr=model.x[2] + model.x[3] >= 1)
    model.cov_e4 = pyo.Constraint(expr=model.x[2] + model.x[3] >= 1)
    model.cov_e5 = pyo.Constraint(expr=model.x[2] + model.x[3] + model.x[4] >= 1)
    model.cov_e6 = pyo.Constraint(expr=model.x[1] >= 1)
    model.cov_e7 = pyo.Constraint(expr=model.x[2] + model.x[3] + model.x[4] >= 1)
    model.cov_e8 = pyo.Constraint(expr=model.x[3] + model.x[4] >= 1)
    model.cov_e9 = pyo.Constraint(expr=model.x[2] + model.x[3] >= 1)
    model.cov_e10 = pyo.Constraint(expr=model.x[1] + model.x[5] >= 1)
    model.cov_e11 = pyo.Constraint(expr=model.x[2] + model.x[4] >= 1)
    model.cov_e12 = pyo.Constraint(expr=model.x[3] + model.x[5] >= 1)
    model.cov_e13 = pyo.Constraint(expr=model.x[3] + model.x[4] >= 1)
    model.cov_e14 = pyo.Constraint(expr=model.x[4] >= 1)
    model.cov_e15 = pyo.Constraint(expr=model.x[1] + model.x[4] + model.x[5] >= 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
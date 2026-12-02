import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    _unused = [
        params["maintenance_0_1"],
        params["maintenance_1_2"],
        params["maintenance_1_7"],
        params["maintenance_2_3"],
        params["maintenance_2_6"],
        params["maintenance_3_4"],
        params["maintenance_3_8"],
        params["maintenance_3_9"],
        params["maintenance_4_5"],
        params["maintenance_4_8"],
        params["maintenance_5_6"],
        params["maintenance_6_7"],
        params["maintenance_7_8"],
        params["maintenance_7_9"],
        params["maintenance_8_9"],
        params["coord_x"],
        params["coord_y"],
    ]
    model = pyo.ConcreteModel()
    model.N = pyo.Set(initialize=range(10))
    edges = [
        (0, 1), (1, 2), (1, 7), (2, 3), (2, 6),
        (3, 4), (3, 8), (3, 9), (4, 5), (4, 8),
        (5, 6), (6, 7), (7, 8), (7, 9), (8, 9),
    ]
    model.E = pyo.Set(initialize=edges, dimen=2)
    cap_map = {
        (0, 1): params["capacity_0_1"],
        (1, 2): params["capacity_1_2"],
        (1, 7): params["capacity_1_7"],
        (2, 3): params["capacity_2_3"],
        (2, 6): params["capacity_2_6"],
        (3, 4): params["capacity_3_4"],
        (3, 8): params["capacity_3_8"],
        (3, 9): params["capacity_3_9"],
        (4, 5): params["capacity_4_5"],
        (4, 8): params["capacity_4_8"],
        (5, 6): params["capacity_5_6"],
        (6, 7): params["capacity_6_7"],
        (7, 8): params["capacity_7_8"],
        (7, 9): params["capacity_7_9"],
        (8, 9): params["capacity_8_9"],
    }
    model.x = pyo.Var(model.N, domain=pyo.Binary)
    model.y = pyo.Var(model.E, domain=pyo.NonNegativeReals)

    def y_con_rule(mdl, i, j):
        return mdl.y[i, j] >= mdl.x[i] - mdl.x[j]

    model.y_con = pyo.Constraint(model.E, rule=y_con_rule)
    model.x[0].fix(1)
    model.x[9].fix(0)
    model.obj = pyo.Objective(
        expr=sum(cap_map[i, j] * model.y[i, j] for i, j in model.E),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
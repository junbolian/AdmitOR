import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    establishment_cost = params["establishment_cost"]
    efficiency_gain = params["efficiency_gain"]
    R1 = params["R1"]
    R2 = params["R2"]
    demand = params["demand"]

    dist = [
        [11, 16, 21, 49, 78, 100, 64, 38, 41, 64],
        [29, 33, 16, 52, 61, 95, 60, 67, 62, 54],
        [64, 43, 71, 40, 81, 79, 53, 22, 13, 63],
        [62, 37, 65, 23, 64, 63, 35, 34, 14, 45],
        [70, 52, 63, 29, 13, 45, 20, 77, 60, 8],
        [56, 53, 43, 55, 43, 84, 55, 87, 77, 45],
        [15, 35, 8, 64, 81, 112, 75, 63, 64, 72],
        [60, 35, 59, 5, 45, 51, 18, 47, 28, 27],
        [32, 17, 41, 42, 79, 92, 58, 18, 22, 62],
        [22, 22, 13, 45, 61, 91, 55, 56, 51, 51],
        [25, 10, 33, 40, 74, 91, 55, 26, 27, 58],
        [73, 61, 62, 48, 20, 62, 41, 91, 77, 29],
        [43, 22, 50, 34, 74, 82, 50, 16, 9, 56],
        [4, 26, 10, 58, 81, 108, 71, 51, 54, 69],
        [46, 26, 42, 17, 39, 63, 26, 53, 39, 24],
        [62, 62, 49, 65, 50, 91, 65, 96, 86, 54],
        [49, 48, 36, 54, 48, 87, 56, 82, 73, 47],
        [6, 20, 16, 53, 79, 104, 67, 43, 46, 66],
        [14, 32, 4, 60, 77, 108, 72, 61, 62, 68],
        [75, 51, 73, 18, 35, 34, 8, 64, 44, 19],
        [33, 25, 44, 51, 88, 102, 67, 16, 28, 72],
        [56, 34, 62, 33, 74, 76, 47, 21, 4, 56],
        [106, 83, 101, 50, 37, 5, 35, 96, 76, 37],
        [23, 9, 30, 40, 74, 92, 56, 28, 29, 58],
        [55, 37, 64, 44, 86, 88, 59, 10, 13, 67],
        [23, 34, 9, 57, 69, 102, 67, 66, 64, 62],
        [34, 29, 24, 40, 50, 82, 47, 63, 55, 42],
        [24, 7, 30, 38, 72, 90, 54, 29, 28, 56],
    ]

    I = range(28)
    J = range(10)

    model = pyo.ConcreteModel()
    model.y = pyo.Var(J, within=pyo.Binary)
    model.z = pyo.Var(I, within=pyo.Binary)

    model.obj = pyo.Objective(
        expr=(
            sum(establishment_cost[j] * model.y[j] for j in J)
            - sum(efficiency_gain[i] * model.z[i] for i in I)
        ),
        sense=pyo.minimize,
    )

    def cover_rule(mod, i):
        return sum(mod.y[j] for j in J if dist[i][j] <= R1) >= 1

    model.cover = pyo.Constraint(I, rule=cover_rule)

    def rapid_rule(mod, i):
        return mod.z[i] <= sum(mod.y[j] for j in J if dist[i][j] <= R2)

    model.rapid = pyo.Constraint(I, rule=rapid_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
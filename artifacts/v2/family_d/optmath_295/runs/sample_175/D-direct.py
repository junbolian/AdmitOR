import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    strategies = [1, 2, 3, 4, 5, 6, 7, 8]
    model.x = pyo.Var(strategies, domain=pyo.Binary)
    costs = {
        1: params["cost_strategy_1"],
        2: params["cost_strategy_2"],
        3: params["cost_strategy_3"],
        4: params["cost_strategy_4"],
        5: params["cost_strategy_5"],
        6: params["cost_strategy_6"],
        7: params["cost_strategy_7"],
        8: params["cost_strategy_8"],
    }
    model.obj = pyo.Objective(
        expr=sum(costs[i] * model.x[i] for i in strategies),
        sense=pyo.minimize,
    )
    coverage = {
        1: [1, 2, 3, 4, 7],
        2: [1, 3, 5, 6, 7, 8],
        3: [2, 3, 4, 5, 7],
        4: [5, 6],
        5: [2, 3, 5, 7, 8],
        6: [3, 6, 7, 8],
        7: [7],
        8: [4, 8],
        9: [2, 3, 6, 8],
        10: [2, 4, 7],
        11: [5, 6],
        12: [1, 2, 4, 7],
        13: [2, 3, 4, 6, 8],
        14: [1, 2, 3, 7],
        15: [5, 6],
        16: [1, 2, 3, 5, 6, 7, 8],
        17: [7],
        18: [1, 4, 6],
        19: [2, 5, 7],
        20: [3, 6],
        21: [1, 4, 5, 6],
        22: [2, 5, 6, 8],
        23: [1, 8],
        24: [4, 5, 6, 8],
        25: [1],
        26: [1, 2, 4, 8],
        27: [7],
        28: [2, 4],
        29: [1, 2, 4, 6],
        30: [7, 8],
        31: [3, 4],
        32: [5, 8],
        33: [4, 6],
        34: [3, 5, 7],
        35: [3, 5, 6],
        36: [1, 3, 4, 5],
        37: [2],
        38: [1, 2, 6],
        39: [1, 2, 3, 4, 7, 8],
    }
    def cover_rule(mod, s):
        return sum(mod.x[i] for i in coverage[s]) >= 1
    model.cover = pyo.Constraint(list(coverage.keys()), rule=cover_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
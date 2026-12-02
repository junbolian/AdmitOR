import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand_0 = params["demand_0"]
    demand_1 = params["demand_1"]
    supply_4 = params["supply_4"]
    supply_5 = params["supply_5"]

    # 6x6 matrices (diagonal unused). Used when the corresponding key is absent.
    default_fixed = [
        [0, 1955, 2050, 1953, 1952, 2046],
        [2009, 0, 1994, 1999, 2023, 2042],
        [1973, 2020, 0, 1990, 2011, 2008],
        [2026, 1991, 2006, 0, 1979, 1967],
        [2046, 2041, 2002, 2030, 0, 2015],
        [2020, 1973, 2022, 1966, 1951, 0],
    ]
    default_variable = [
        [0, 20, 20, 19, 21, 20],
        [21, 0, 19, 21, 19, 20],
        [21, 21, 0, 20, 19, 19],
        [20, 20, 19, 0, 20, 19],
        [19, 19, 21, 20, 0, 21],
        [21, 19, 19, 20, 20, 0],
    ]
    default_capacity = [
        [0, 129, 131, 246, 208, 152],
        [149, 0, 147, 164, 135, 229],
        [250, 131, 0, 177, 144, 170],
        [163, 196, 228, 0, 150, 185],
        [225, 205, 215, 240, 0, 243],
        [154, 230, 182, 248, 146, 0],
    ]

    fixed_cost = params["fixed_cost"] if "fixed_cost" in params else default_fixed
    variable_cost = params["variable_cost"] if "variable_cost" in params else default_variable
    capacity = params["capacity"] if "capacity" in params else default_capacity

    nodes = range(6)
    b = [0.0] * 6
    b[0] = -float(demand_0)
    b[1] = -float(demand_1)
    b[4] = float(supply_4)
    b[5] = float(supply_5)

    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=[(i, j) for i in nodes for j in nodes if i != j])
    model.flow = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)
    model.establish = pyo.Var(model.arcs, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(
            float(fixed_cost[i][j]) * mdl.establish[i, j]
            + float(variable_cost[i][j]) * mdl.flow[i, j]
            for (i, j) in mdl.arcs
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mdl, i):
        outflow = sum(mdl.flow[i, j] for j in nodes if j != i)
        inflow = sum(mdl.flow[j, i] for j in nodes if j != i)
        return outflow - inflow == b[i]

    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    def cap_rule(mdl, i, j):
        return mdl.flow[i, j] <= float(capacity[i][j]) * mdl.establish[i, j]

    model.capacity_con = pyo.Constraint(model.arcs, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
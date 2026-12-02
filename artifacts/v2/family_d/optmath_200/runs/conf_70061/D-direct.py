import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    fixed_cost = params["fixed_cost_facility"]
    capacity = params["capacity_facility"]
    demand = params["demand_customer"]
    shipping = params["shipping_cost_per_unit"]

    facilities = range(6)
    customers = range(11)

    first = shipping[0]
    nested = isinstance(first, (list, tuple, dict))

    def ship_cost(i, j):
        if nested:
            row = shipping[i]
            if isinstance(row, dict):
                if j in row:
                    return row[j]
                return row["customer_%d" % j]
            return row[j]
        return shipping[i * 11 + j]

    model = pyo.ConcreteModel()

    model.y = pyo.Var(facilities, domain=pyo.Binary)
    model.x = pyo.Var(facilities, customers, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return (
            sum(fixed_cost[i] * mod.y[i] for i in facilities)
            + sum(ship_cost(i, j) * mod.x[i, j] for i in facilities for j in customers)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in facilities) == demand[j]

    model.demand_con = pyo.Constraint(customers, rule=demand_rule)

    def capacity_rule(mod, i):
        return sum(mod.x[i, j] for j in customers) <= capacity[i] * mod.y[i]

    model.capacity_con = pyo.Constraint(facilities, rule=capacity_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
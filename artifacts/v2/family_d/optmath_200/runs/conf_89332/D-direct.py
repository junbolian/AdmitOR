import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    demand = params["demand"]
    capacity = params["capacity"]
    serving_cost = params["serving_cost"]

    n_fac = len(fixed_cost)
    n_cus = len(demand)

    model = pyo.ConcreteModel()

    model.y = pyo.Var(range(n_fac), domain=pyo.Binary)
    model.x = pyo.Var(range(n_cus), range(n_fac), domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=(
            sum(fixed_cost[f] * model.y[f] for f in range(n_fac))
            + sum(
                serving_cost[c][f] * model.x[c, f]
                for c in range(n_cus)
                for f in range(n_fac)
            )
        ),
        sense=pyo.minimize,
    )

    def demand_rule(m, c):
        return sum(m.x[c, f] for f in range(n_fac)) == demand[c]

    model.demand_con = pyo.Constraint(range(n_cus), rule=demand_rule)

    def cap_rule(m, f):
        return sum(m.x[c, f] for c in range(n_cus)) <= capacity[f] * m.y[f]

    model.cap_con = pyo.Constraint(range(n_fac), rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
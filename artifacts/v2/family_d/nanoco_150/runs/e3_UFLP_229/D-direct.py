import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    I = range(19)
    J = range(5)
    fixed_costs = [
        params["fixed_cost_hub_0"],
        params["fixed_cost_hub_1"],
        params["fixed_cost_hub_2"],
        params["fixed_cost_hub_3"],
        params["fixed_cost_hub_4"],
    ]
    response_time = params["response_time"]
    model.y = pyo.Var(J, domain=pyo.Binary)
    model.x = pyo.Var(I, J, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=(
            sum(fixed_costs[j] * model.y[j] for j in J)
            + sum(response_time[i][j] * model.x[i, j] for i in I for j in J)
        ),
        sense=pyo.minimize,
    )

    def assign_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) == 1

    model.assign = pyo.Constraint(I, rule=assign_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= mdl.y[j]

    model.link = pyo.Constraint(I, J, rule=link_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
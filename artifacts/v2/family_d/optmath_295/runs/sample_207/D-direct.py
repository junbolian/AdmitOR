import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand_A = params["demand_A"]
    demand_B = params["demand_B"]
    prod_cost_A = params["prod_cost_A"]
    prod_cost_B = params["prod_cost_B"]
    setup_cost_A = params["setup_cost_A"]
    setup_cost_B = params["setup_cost_B"]
    hold_cost_A = params["hold_cost_A"]
    hold_cost_B = params["hold_cost_B"]
    capacity = params["capacity"]
    resource_A = params["resource_A"]
    resource_B = params["resource_B"]
    limit_A = params["limit_A"]
    limit_B = params["limit_B"]

    weeks = range(7)
    model = pyo.ConcreteModel()

    model.prod_A = pyo.Var(weeks, domain=pyo.NonNegativeReals)
    model.prod_B = pyo.Var(weeks, domain=pyo.NonNegativeReals)
    model.inv_A = pyo.Var(weeks, domain=pyo.NonNegativeReals)
    model.inv_B = pyo.Var(weeks, domain=pyo.NonNegativeReals)
    model.setup_A = pyo.Var(weeks, domain=pyo.Binary)
    model.setup_B = pyo.Var(weeks, domain=pyo.Binary)

    def inv_balance_A(mdl, t):
        if t == 0:
            return mdl.inv_A[t] == mdl.prod_A[t] - demand_A[t]
        return mdl.inv_A[t] == mdl.inv_A[t - 1] + mdl.prod_A[t] - demand_A[t]

    def inv_balance_B(mdl, t):
        if t == 0:
            return mdl.inv_B[t] == mdl.prod_B[t] - demand_B[t]
        return mdl.inv_B[t] == mdl.inv_B[t - 1] + mdl.prod_B[t] - demand_B[t]

    model.inv_balance_A = pyo.Constraint(weeks, rule=inv_balance_A)
    model.inv_balance_B = pyo.Constraint(weeks, rule=inv_balance_B)

    def setup_limit_A(mdl, t):
        return mdl.prod_A[t] <= limit_A[t] * mdl.setup_A[t]

    def setup_limit_B(mdl, t):
        return mdl.prod_B[t] <= limit_B[t] * mdl.setup_B[t]

    model.setup_limit_A = pyo.Constraint(weeks, rule=setup_limit_A)
    model.setup_limit_B = pyo.Constraint(weeks, rule=setup_limit_B)

    def resource_capacity(mdl, t):
        return (resource_A * mdl.prod_A[t] + resource_B * mdl.prod_B[t]
                <= capacity[t])

    model.resource_capacity = pyo.Constraint(weeks, rule=resource_capacity)

    def total_cost(mdl):
        return sum(
            prod_cost_A[t] * mdl.prod_A[t]
            + prod_cost_B[t] * mdl.prod_B[t]
            + setup_cost_A[t] * mdl.setup_A[t]
            + setup_cost_B[t] * mdl.setup_B[t]
            + hold_cost_A[t] * mdl.inv_A[t]
            + hold_cost_B[t] * mdl.inv_B[t]
            for t in weeks
        )

    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
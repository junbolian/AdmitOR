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
    usage_A = params["usage_A"]
    usage_B = params["usage_B"]
    prod_ub_A = params["prod_ub_A"]
    prod_ub_B = params["prod_ub_B"]

    periods = [0, 1, 2, 3]
    model = pyo.ConcreteModel()

    model.prod_A = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.prod_B = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.setup_A = pyo.Var(periods, domain=pyo.Binary)
    model.setup_B = pyo.Var(periods, domain=pyo.Binary)
    model.inv_A = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.inv_B = pyo.Var(periods, domain=pyo.NonNegativeReals)

    def inv_balance_A(mdl, t):
        if t == 0:
            return mdl.inv_A[t] == mdl.prod_A[t] - demand_A[t]
        return mdl.inv_A[t] == mdl.inv_A[t - 1] + mdl.prod_A[t] - demand_A[t]

    def inv_balance_B(mdl, t):
        if t == 0:
            return mdl.inv_B[t] == mdl.prod_B[t] - demand_B[t]
        return mdl.inv_B[t] == mdl.inv_B[t - 1] + mdl.prod_B[t] - demand_B[t]

    model.inv_balance_A = pyo.Constraint(periods, rule=inv_balance_A)
    model.inv_balance_B = pyo.Constraint(periods, rule=inv_balance_B)

    def resource_limit(mdl, t):
        return usage_A * mdl.prod_A[t] + usage_B * mdl.prod_B[t] <= capacity[t]

    model.resource_limit = pyo.Constraint(periods, rule=resource_limit)

    def setup_link_A(mdl, t):
        return mdl.prod_A[t] <= prod_ub_A[t] * mdl.setup_A[t]

    def setup_link_B(mdl, t):
        return mdl.prod_B[t] <= prod_ub_B[t] * mdl.setup_B[t]

    model.setup_link_A = pyo.Constraint(periods, rule=setup_link_A)
    model.setup_link_B = pyo.Constraint(periods, rule=setup_link_B)

    def total_cost(mdl):
        return sum(
            prod_cost_A[t] * mdl.prod_A[t]
            + prod_cost_B[t] * mdl.prod_B[t]
            + setup_cost_A[t] * mdl.setup_A[t]
            + setup_cost_B[t] * mdl.setup_B[t]
            + hold_cost_A[t] * mdl.inv_A[t]
            + hold_cost_B[t] * mdl.inv_B[t]
            for t in periods
        )

    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
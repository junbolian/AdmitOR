import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cum_A = params["cumulative_demand_A"]
    cum_B = params["cumulative_demand_B"]
    pc_A = params["production_cost_A"]
    pc_B = params["production_cost_B"]
    sc_A = params["setup_cost_A"]
    sc_B = params["setup_cost_B"]
    hc_A = params["holding_cost_A"]
    hc_B = params["holding_cost_B"]
    ru_A = params["resource_usage_A"]
    ru_B = params["resource_usage_B"]
    cap = params["resource_capacity"]

    n = len(cum_A)
    T = range(n)
    last = n - 1

    d_A = [cum_A[0]] + [cum_A[t] - cum_A[t - 1] for t in range(1, n)]
    d_B = [cum_B[0]] + [cum_B[t] - cum_B[t - 1] for t in range(1, n)]
    rem_A = [sum(d_A[k] for k in range(t, n)) for t in T]
    rem_B = [sum(d_B[k] for k in range(t, n)) for t in T]

    model = pyo.ConcreteModel()
    model.T = pyo.Set(initialize=list(T))

    model.xA = pyo.Var(model.T, within=pyo.NonNegativeReals)
    model.xB = pyo.Var(model.T, within=pyo.NonNegativeReals)
    model.yA = pyo.Var(model.T, within=pyo.Binary)
    model.yB = pyo.Var(model.T, within=pyo.Binary)
    model.IA = pyo.Var(model.T, within=pyo.NonNegativeReals)
    model.IB = pyo.Var(model.T, within=pyo.NonNegativeReals)

    def inv_balance_A(mdl, t):
        prev = 0.0 if t == 0 else mdl.IA[t - 1]
        return mdl.IA[t] == prev + mdl.xA[t] - d_A[t]
    model.inv_balance_A = pyo.Constraint(model.T, rule=inv_balance_A)

    def inv_balance_B(mdl, t):
        prev = 0.0 if t == 0 else mdl.IB[t - 1]
        return mdl.IB[t] == prev + mdl.xB[t] - d_B[t]
    model.inv_balance_B = pyo.Constraint(model.T, rule=inv_balance_B)

    model.end_inv_A = pyo.Constraint(expr=model.IA[last] == 0)
    model.end_inv_B = pyo.Constraint(expr=model.IB[last] == 0)

    def link_A(mdl, t):
        return mdl.xA[t] <= rem_A[t] * mdl.yA[t]
    model.link_A = pyo.Constraint(model.T, rule=link_A)

    def link_B(mdl, t):
        return mdl.xB[t] <= rem_B[t] * mdl.yB[t]
    model.link_B = pyo.Constraint(model.T, rule=link_B)

    def resource_limit(mdl, t):
        return ru_A * mdl.xA[t] + ru_B * mdl.xB[t] <= cap[t]
    model.resource_limit = pyo.Constraint(model.T, rule=resource_limit)

    def total_cost(mdl):
        return sum(
            pc_A[t] * mdl.xA[t] + pc_B[t] * mdl.xB[t]
            + sc_A[t] * mdl.yA[t] + sc_B[t] * mdl.yB[t]
            + hc_A[t] * mdl.IA[t] + hc_B[t] * mdl.IB[t]
            for t in mdl.T
        )
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
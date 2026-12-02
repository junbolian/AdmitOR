import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    T = [0, 1, 2, 3, 4]

    dem_A_cum = params["demand_A_cumulative"]
    dem_B_cum = params["demand_B_cumulative"]
    pc_A = params["prod_cost_A"]
    pc_B = params["prod_cost_B"]
    sc_A = params["setup_cost_A"]
    sc_B = params["setup_cost_B"]
    hc_A = params["hold_cost_A"]
    hc_B = params["hold_cost_B"]
    ru_A = params["resource_use_A"]
    ru_B = params["resource_use_B"]
    res_cap = params["resource_capacity"]
    max_A = params["max_prod_A"]
    max_B = params["max_prod_B"]

    dem_A = [dem_A_cum[0]] + [dem_A_cum[t] - dem_A_cum[t - 1] for t in range(1, 5)]
    dem_B = [dem_B_cum[0]] + [dem_B_cum[t] - dem_B_cum[t - 1] for t in range(1, 5)]

    model.prod_A = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.prod_B = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.inv_A = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.inv_B = pyo.Var(T, domain=pyo.NonNegativeReals)
    model.setup_A = pyo.Var(T, domain=pyo.Binary)
    model.setup_B = pyo.Var(T, domain=pyo.Binary)

    def obj_rule(m):
        return (
            sum(pc_A[t] * m.prod_A[t] + sc_A[t] * m.setup_A[t] + hc_A[t] * m.inv_A[t] for t in T)
            + sum(pc_B[t] * m.prod_B[t] + sc_B[t] * m.setup_B[t] + hc_B[t] * m.inv_B[t] for t in T)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def inv_bal_A_rule(m, t):
        if t == 0:
            return m.inv_A[t] == m.prod_A[t] - dem_A[t]
        return m.inv_A[t] == m.inv_A[t - 1] + m.prod_A[t] - dem_A[t]

    model.inv_bal_A = pyo.Constraint(T, rule=inv_bal_A_rule)

    def inv_bal_B_rule(m, t):
        if t == 0:
            return m.inv_B[t] == m.prod_B[t] - dem_B[t]
        return m.inv_B[t] == m.inv_B[t - 1] + m.prod_B[t] - dem_B[t]

    model.inv_bal_B = pyo.Constraint(T, rule=inv_bal_B_rule)

    model.final_inv_A = pyo.Constraint(expr=model.inv_A[4] == 0)
    model.final_inv_B = pyo.Constraint(expr=model.inv_B[4] == 0)

    def setup_A_rule(m, t):
        return m.prod_A[t] <= max_A[t] * m.setup_A[t]

    model.setup_link_A = pyo.Constraint(T, rule=setup_A_rule)

    def setup_B_rule(m, t):
        return m.prod_B[t] <= max_B[t] * m.setup_B[t]

    model.setup_link_B = pyo.Constraint(T, rule=setup_B_rule)

    def resource_rule(m, t):
        return ru_A * m.prod_A[t] + ru_B * m.prod_B[t] <= res_cap[t]

    model.resource_cap = pyo.Constraint(T, rule=resource_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
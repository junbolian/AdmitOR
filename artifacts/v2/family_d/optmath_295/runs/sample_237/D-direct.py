import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    C = range(5)
    Mkt = range(4)
    P = range(2)

    profit = {}
    for c in C:
        for ma in Mkt:
            for p in P:
                profit[(c, ma, p)] = params[f"profit_co{c}_ma{ma}_pr{p}"]

    demand = {}
    for ma in Mkt:
        for p in P:
            demand[(ma, p)] = params[f"demand_ma{ma}_pr{p}"]

    model.qty = pyo.Var(C, Mkt, P, domain=pyo.NonNegativeReals)

    def obj_rule(mdl):
        return sum(
            profit[(c, ma, p)] * mdl.qty[c, ma, p]
            for c in C for ma in Mkt for p in P
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def dem_rule(mdl, ma, p):
        return sum(mdl.qty[c, ma, p] for c in C) == demand[(ma, p)]

    model.demand_con = pyo.Constraint(Mkt, P, rule=dem_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}
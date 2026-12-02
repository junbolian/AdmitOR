import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    T = 6
    M = range(T)
    pc = params["production_cost"]
    fc = params["fixed_order_cost"]
    hc = params["holding_cost"]
    bc = params["backlog_cost"]
    dem = params["demand"]
    cap = params["production_capacity"]

    model.order = pyo.Var(M, domain=pyo.Binary)
    model.produce = pyo.Var(M, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(M, domain=pyo.NonNegativeReals)
    model.back = pyo.Var(M, domain=pyo.NonNegativeReals)

    def cap_rule(mod, t):
        return mod.produce[t] <= cap * mod.order[t]
    model.cap_con = pyo.Constraint(M, rule=cap_rule)

    def bal_rule(mod, t):
        prev = 0 if t == 0 else mod.inv[t - 1] - mod.back[t - 1]
        return mod.inv[t] - mod.back[t] == prev + mod.produce[t] - dem[t]
    model.bal_con = pyo.Constraint(M, rule=bal_rule)

    model.end_inv = pyo.Constraint(expr=model.inv[T - 1] == 0)
    model.end_back = pyo.Constraint(expr=model.back[T - 1] == 0)

    def obj_rule(mod):
        return sum(
            pc[t] * mod.produce[t]
            + fc[t] * mod.order[t]
            + hc[t] * mod.inv[t]
            + bc[t] * mod.back[t]
            for t in M
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
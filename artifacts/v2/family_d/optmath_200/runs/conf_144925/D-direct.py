import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_periods = 5
    model.periods = pyo.RangeSet(0, n_periods - 1)
    model.setup = pyo.Var(model.periods, domain=pyo.Binary)
    model.produce = pyo.Var(model.periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.periods, domain=pyo.NonNegativeReals)
    model.back = pyo.Var(model.periods, domain=pyo.NonNegativeReals)

    def prod_cap_rule(mod, t):
        return mod.produce[t] <= params["production_capacity"] * mod.setup[t]
    model.prod_cap = pyo.Constraint(model.periods, rule=prod_cap_rule)

    def bal_rule(mod, t):
        if t == 0:
            return mod.produce[t] + mod.back[t] == params["demand"][t] + mod.inv[t]
        else:
            return (mod.produce[t] + mod.inv[t - 1] + mod.back[t]
                    == params["demand"][t] + mod.inv[t] + mod.back[t - 1])
    model.balance = pyo.Constraint(model.periods, rule=bal_rule)

    model.final_inv = pyo.Constraint(expr=model.inv[n_periods - 1] == 0)
    model.final_back = pyo.Constraint(expr=model.back[n_periods - 1] == 0)

    def objective_rule(mod):
        return sum(
            params["fixed_setup_cost"][t] * mod.setup[t]
            + params["variable_production_cost"][t] * mod.produce[t]
            + params["inventory_holding_cost"][t] * mod.inv[t]
            + params["backlog_penalty"][t] * mod.back[t]
            for t in mod.periods
        )
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
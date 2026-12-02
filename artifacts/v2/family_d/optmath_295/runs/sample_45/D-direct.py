import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    P = [0, 1, 2]
    T = [0, 1, 2, 3]
    profit = params["profit_per_unit"]
    hcost = params["holding_cost"]
    mhours = params["machine_hours_per_unit"]
    gcap = params["grinder_capacity"]
    dcap = params["drill_capacity"]
    bcap = params["borer_capacity"]
    icap = params["inventory_capacity"]
    slim = params["sales_limit"]
    tinv = params["target_inventory"]

    model.production = pyo.Var(P, T, within=pyo.NonNegativeReals)
    model.inventory = pyo.Var(P, T, within=pyo.NonNegativeReals)
    model.sales = pyo.Var(P, T, within=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(profit[p] * mdl.sales[p, t] - hcost * mdl.inventory[p, t]
                   for p in P for t in T)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def init_balance_rule(mdl, p):
        return mdl.production[p, 0] == mdl.sales[p, 0] + mdl.inventory[p, 0]
    model.init_balance = pyo.Constraint(P, rule=init_balance_rule)

    def balance_rule(mdl, p, t):
        return (mdl.production[p, t] + mdl.inventory[p, t - 1]
                == mdl.sales[p, t] + mdl.inventory[p, t])
    model.balance = pyo.Constraint(P, [1, 2, 3], rule=balance_rule)

    def grinder_rule(mdl, t):
        return sum(mhours[p][0] * mdl.production[p, t] for p in P) <= gcap[t]
    model.grinder_cap = pyo.Constraint(T, rule=grinder_rule)

    def drill_rule(mdl, t):
        return sum(mhours[p][1] * mdl.production[p, t] for p in P) <= dcap[t]
    model.drill_cap = pyo.Constraint(T, rule=drill_rule)

    def borer_rule(mdl, t):
        return sum(mhours[p][2] * mdl.production[p, t] for p in P) <= bcap[t]
    model.borer_cap = pyo.Constraint(T, rule=borer_rule)

    def inv_cap_rule(mdl, p, t):
        return mdl.inventory[p, t] <= icap
    model.inv_capacity = pyo.Constraint(P, T, rule=inv_cap_rule)

    def sales_cap_rule(mdl, p, t):
        return mdl.sales[p, t] <= slim[t][p]
    model.sales_capacity = pyo.Constraint(P, T, rule=sales_cap_rule)

    def target_rule(mdl, p):
        return mdl.inventory[p, 3] == tinv[p]
    model.target_inv = pyo.Constraint(P, rule=target_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
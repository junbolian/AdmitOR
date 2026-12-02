import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    periods = [0, 1, 2, 3]
    products = [0, 1]
    model.periods = pyo.Set(initialize=periods)
    model.products = pyo.Set(initialize=products)

    model.prod = pyo.Var(model.products, model.periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.products, model.periods, domain=pyo.NonNegativeReals)
    model.inv = pyo.Var(model.products, model.periods, domain=pyo.NonNegativeReals)

    profit = {0: params["profit_product0"], 1: params["profit_product1"]}
    holding = params["holding_cost"]

    def obj_rule(mdl):
        return sum(
            profit[p] * mdl.sales[p, t] - holding * mdl.inv[p, t]
            for p in mdl.products
            for t in mdl.periods
        )

    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def balance0_rule(mdl, p):
        return mdl.prod[p, 0] == mdl.sales[p, 0] + mdl.inv[p, 0]

    model.balance0 = pyo.Constraint(model.products, rule=balance0_rule)

    def balance_rule(mdl, p, t):
        return mdl.inv[p, t - 1] + mdl.prod[p, t] == mdl.sales[p, t] + mdl.inv[p, t]

    model.balance = pyo.Constraint(model.products, [1, 2, 3], rule=balance_rule)

    grinder_req = {
        0: params["grinder_req_product0"],
        1: params["grinder_req_product1"],
    }
    drill_req = {
        0: params["drill_req_product0"],
        1: params["drill_req_product1"],
    }
    borer_req = {
        0: params["borer_req_product0"],
        1: params["borer_req_product1"],
    }
    grinder_cap = params["grinder_capacity"]
    drill_cap = params["drill_capacity"]
    borer_cap = params["borer_capacity"]

    def grinder_rule(mdl, t):
        return (
            sum(grinder_req[p] * mdl.prod[p, t] for p in mdl.products)
            <= grinder_cap[t]
        )

    model.grinder_cap = pyo.Constraint(model.periods, rule=grinder_rule)

    def drill_rule(mdl, t):
        return (
            sum(drill_req[p] * mdl.prod[p, t] for p in mdl.products) <= drill_cap[t]
        )

    model.drill_cap = pyo.Constraint(model.periods, rule=drill_rule)

    def borer_rule(mdl, t):
        return (
            sum(borer_req[p] * mdl.prod[p, t] for p in mdl.products) <= borer_cap[t]
        )

    model.borer_cap = pyo.Constraint(model.periods, rule=borer_rule)

    inv_lim = params["inventory_limit"]

    def inv_limit_rule(mdl, p, t):
        return mdl.inv[p, t] <= inv_lim

    model.inv_limit = pyo.Constraint(model.products, model.periods, rule=inv_limit_rule)

    sales_lim = {
        0: params["sales_limit_product0"],
        1: params["sales_limit_product1"],
    }

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_lim[p][t]

    model.sales_limit = pyo.Constraint(
        model.products, model.periods, rule=sales_limit_rule
    )

    def target0_rule(mdl):
        return mdl.inv[0, 3] == params["target_inventory_product0"]

    model.target0 = pyo.Constraint(rule=target0_rule)

    def target1_rule(mdl):
        return mdl.inv[1, 3] == params["target_inventory_product1"]

    model.target1 = pyo.Constraint(rule=target1_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from numbers import Number

def solve(params):
    profit = params["profit_per_unit"]
    hold = params["holding_cost"]
    g_hrs = params["grinder_hours_per_unit"]
    d_hrs = params["drill_hours_per_unit"]
    b_hrs = params["borer_hours_per_unit"]
    g_cap = params["grinder_capacity"]
    d_cap = params["drill_capacity"]
    b_cap = params["borer_capacity"]
    inv_max = params["inventory_limit"]
    sales_max = params["sales_limit"]
    targ = params["target_inventory"]

    def _at(data, index):
        if isinstance(data, Number):
            return data
        return data[index]

    n_p = len(profit)
    n_t = len(sales_max[0])

    model = pyo.ConcreteModel()
    model.products = pyo.RangeSet(0, n_p - 1)
    model.periods = pyo.RangeSet(0, n_t - 1)

    model.production = pyo.Var(model.products, model.periods, within=pyo.NonNegativeReals)
    model.inventory = pyo.Var(model.products, model.periods, within=pyo.NonNegativeReals)
    model.sales = pyo.Var(model.products, model.periods, within=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return sum(
            profit[p] * mdl.sales[p, t] - hold[p] * mdl.inventory[p, t]
            for p in mdl.products
            for t in mdl.periods
        )
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    def initial_balance_rule(mdl, p):
        return mdl.production[p, 0] == mdl.sales[p, 0] + mdl.inventory[p, 0]
    model.initial_balance = pyo.Constraint(model.products, rule=initial_balance_rule)

    def inventory_balance_rule(mdl, p, t):
        if t == 0:
            return pyo.Constraint.Skip
        return mdl.inventory[p, t - 1] + mdl.production[p, t] == mdl.sales[p, t] + mdl.inventory[p, t]
    model.inventory_balance = pyo.Constraint(model.products, model.periods, rule=inventory_balance_rule)

    def grinder_capacity_rule(mdl, t):
        return sum(g_hrs[p] * mdl.production[p, t] for p in mdl.products) <= _at(g_cap, t)
    model.grinder_capacity_con = pyo.Constraint(model.periods, rule=grinder_capacity_rule)

    def drill_capacity_rule(mdl, t):
        return sum(d_hrs[p] * mdl.production[p, t] for p in mdl.products) <= _at(d_cap, t)
    model.drill_capacity_con = pyo.Constraint(model.periods, rule=drill_capacity_rule)

    def borer_capacity_rule(mdl, t):
        return sum(b_hrs[p] * mdl.production[p, t] for p in mdl.products) <= _at(b_cap, t)
    model.borer_capacity_con = pyo.Constraint(model.periods, rule=borer_capacity_rule)

    def inventory_limit_rule(mdl, p, t):
        lim = inv_max
        if not isinstance(lim, Number):
            lim = lim[p]
            if not isinstance(lim, Number):
                lim = lim[t]
        return mdl.inventory[p, t] <= lim
    model.inventory_limit_con = pyo.Constraint(model.products, model.periods, rule=inventory_limit_rule)

    def sales_limit_rule(mdl, p, t):
        return mdl.sales[p, t] <= sales_max[p][t]
    model.sales_limit_con = pyo.Constraint(model.products, model.periods, rule=sales_limit_rule)

    def target_inventory_rule(mdl, p):
        return mdl.inventory[p, n_t - 1] == _at(targ, p)
    model.target_inventory_con = pyo.Constraint(model.products, rule=target_inventory_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
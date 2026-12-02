import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [0, 1, 2]
    periods = [0, 1, 2, 3, 4]

    production_cost = params["production_cost"]
    setup_cost = params["setup_cost"]
    holding_cost = params["holding_cost"]
    cumulative_demand = params["cumulative_demand"]
    resource_capacity = params["resource_capacity"]
    resource_consumption = params["resource_consumption"]
    max_production_if_setup = params["max_production_if_setup"]

    demand = []
    for p in products:
        dem_p = [cumulative_demand[p][0]]
        for t in range(1, 5):
            dem_p.append(cumulative_demand[p][t] - cumulative_demand[p][t - 1])
        demand.append(dem_p)

    model.production = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.setup = pyo.Var(products, periods, domain=pyo.Binary)

    def objective_rule(mod):
        total = 0.0
        for p in products:
            for t in periods:
                total += production_cost[p][t] * mod.production[p, t]
                total += setup_cost[p][t] * mod.setup[p, t]
                total += holding_cost[p][t] * mod.inventory[p, t]
        return total

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def inventory_balance_rule(mod, p, t):
        if t == 0:
            return mod.inventory[p, t] == mod.production[p, t] - demand[p][t]
        return mod.inventory[p, t] == mod.inventory[p, t - 1] + mod.production[p, t] - demand[p][t]

    model.inventory_balance = pyo.Constraint(products, periods, rule=inventory_balance_rule)

    def final_inventory_rule(mod, p):
        return mod.inventory[p, 4] == 0

    model.final_inventory = pyo.Constraint(products, rule=final_inventory_rule)

    def production_setup_rule(mod, p, t):
        return mod.production[p, t] <= max_production_if_setup[p][t] * mod.setup[p, t]

    model.production_setup = pyo.Constraint(products, periods, rule=production_setup_rule)

    def resource_rule(mod, t):
        return sum(resource_consumption[p] * mod.production[p, t] for p in products) <= resource_capacity[t]

    model.resource_limit = pyo.Constraint(periods, rule=resource_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
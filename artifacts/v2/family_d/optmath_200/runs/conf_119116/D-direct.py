import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    holding_cost_per_unit = params["holding_cost_per_unit"]
    grinder_hours_per_unit = params["grinder_hours_per_unit"]
    drill_hours_per_unit = params["drill_hours_per_unit"]
    borer_hours_per_unit = params["borer_hours_per_unit"]
    grinder_capacity = params["grinder_capacity"]
    drill_capacity = params["drill_capacity"]
    borer_capacity = params["borer_capacity"]
    inventory_limit = params["inventory_limit"]
    sales_limit = params["sales_limit"]
    final_inventory = params["final_inventory"]

    model = pyo.ConcreteModel()
    products = range(3)
    periods = range(4)

    model.production = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.sales = pyo.Var(products, periods, domain=pyo.NonNegativeReals)
    model.inventory = pyo.Var(products, periods, domain=pyo.NonNegativeReals)

    model.profit = pyo.Objective(
        expr=sum(
            profit_per_unit[p] * model.sales[p, t]
            - holding_cost_per_unit * model.inventory[p, t]
            for p in products
            for t in periods
        ),
        sense=pyo.maximize,
    )

    model.balance = pyo.ConstraintList()
    for p in products:
        model.balance.add(
            model.production[p, 0] == model.sales[p, 0] + model.inventory[p, 0]
        )
        for t in range(1, 4):
            model.balance.add(
                model.inventory[p, t - 1] + model.production[p, t]
                == model.sales[p, t] + model.inventory[p, t]
            )

    model.machine_limits = pyo.ConstraintList()
    for t in periods:
        model.machine_limits.add(
            sum(grinder_hours_per_unit[p] * model.production[p, t] for p in products)
            <= grinder_capacity[t]
        )
        model.machine_limits.add(
            sum(drill_hours_per_unit[p] * model.production[p, t] for p in products)
            <= drill_capacity[t]
        )
        model.machine_limits.add(
            sum(borer_hours_per_unit[p] * model.production[p, t] for p in products)
            <= borer_capacity[t]
        )

    model.bounds = pyo.ConstraintList()
    for p in products:
        for t in periods:
            model.bounds.add(model.inventory[p, t] <= inventory_limit)
            model.bounds.add(model.sales[p, t] <= sales_limit[t][p])
        model.bounds.add(model.inventory[p, 3] == final_inventory[p])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.profit))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
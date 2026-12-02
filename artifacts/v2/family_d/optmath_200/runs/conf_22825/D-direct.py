import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    profit_per_unit = params["profit_per_unit"]
    time_per_unit = params["time_per_unit"]
    total_capacity_hours = params["total_capacity_hours"]
    min_demand = params["min_demand"]
    max_demand = params["max_demand"]

    model = pyo.ConcreteModel()
    products = range(10)

    model.x = pyo.Var(products, domain=pyo.NonNegativeReals)

    for i in products:
        model.x[i].setlb(min_demand[i])
        model.x[i].setub(max_demand[i])

    def obj_rule(mdl):
        return sum(profit_per_unit[i] * mdl.x[i] for i in products)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def cap_rule(mdl):
        return sum(time_per_unit[i] * mdl.x[i] for i in products) <= total_capacity_hours

    model.capacity = pyo.Constraint(rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
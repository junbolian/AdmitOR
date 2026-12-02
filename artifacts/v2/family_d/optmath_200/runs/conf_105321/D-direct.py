import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    capacity = params["capacity"]
    contract_demand = params["contract_demand"]
    min_delivery = params["min_delivery"]
    min_producers = params["min_producers_per_contract"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 3)
    model.J = pyo.RangeSet(0, 3)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for i in mod.I for j in mod.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.J) <= capacity[i]
    model.capacity_con = pyo.Constraint(model.I, rule=cap_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.I) >= contract_demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def producers_rule(mod, j):
        return sum(mod.y[i, j] for i in mod.I) >= min_producers
    model.producers_con = pyo.Constraint(model.J, rule=producers_rule)

    def upper_link_rule(mod, i, j):
        return mod.x[i, j] <= capacity[i] * mod.y[i, j]
    model.upper_link = pyo.Constraint(model.I, model.J, rule=upper_link_rule)

    def lower_link_rule(mod, i, j):
        return mod.x[i, j] >= min_delivery[i] * mod.y[i, j]
    model.lower_link = pyo.Constraint(model.I, model.J, rule=lower_link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible or failed"}
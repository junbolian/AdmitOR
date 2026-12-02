import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply_flat = params["supply"]
    demand_flat = params["demand"]
    cost_flat = params["cost"]
    capacity_flat = params["capacity"]

    origins = range(4)
    dests = range(5)
    products = range(2)

    def supply_of(i, k):
        return supply_flat[i * 2 + k]

    def demand_of(j, k):
        return demand_flat[j * 2 + k]

    def cost_of(i, j, k):
        return cost_flat[(i * 5 + j) * 2 + k]

    def capacity_of(i, j):
        return capacity_flat[i * 5 + j]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(origins, dests, products, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i, k):
        return sum(mdl.x[i, j, k] for j in dests) == supply_of(i, k)
    model.supply_con = pyo.Constraint(origins, products, rule=supply_rule)

    def demand_rule(mdl, j, k):
        return sum(mdl.x[i, j, k] for i in origins) == demand_of(j, k)
    model.demand_con = pyo.Constraint(dests, products, rule=demand_rule)

    def capacity_rule(mdl, i, j):
        return sum(mdl.x[i, j, k] for k in products) <= capacity_of(i, j)
    model.capacity_con = pyo.Constraint(origins, dests, rule=capacity_rule)

    def obj_rule(mdl):
        return sum(cost_of(i, j, k) * mdl.x[i, j, k]
                   for i in origins for j in dests for k in products)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
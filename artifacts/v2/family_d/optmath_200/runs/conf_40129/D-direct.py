import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    capacities = params["capacities"]
    demands = params["demands"]
    shipping_costs = params["shipping_costs"]

    n_fac = len(fixed_costs)
    n_cust = len(demands)

    model = pyo.ConcreteModel()
    model.facilities = pyo.RangeSet(0, n_fac - 1)
    model.customers = pyo.RangeSet(0, n_cust - 1)

    model.y = pyo.Var(model.facilities, domain=pyo.Binary)
    model.x = pyo.Var(model.facilities, model.customers, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        fixed = sum(fixed_costs[i] * m.y[i] for i in m.facilities)
        ship = sum(shipping_costs[i][j] * m.x[i, j] for i in m.facilities for j in m.customers)
        return fixed + ship

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in m.facilities) == demands[j]

    model.demand_con = pyo.Constraint(model.customers, rule=demand_rule)

    def capacity_rule(m, i):
        return sum(m.x[i, j] for j in m.customers) <= capacities[i] * m.y[i]

    model.capacity_con = pyo.Constraint(model.facilities, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
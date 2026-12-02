import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    shipping_costs = params["shipping_costs"]
    demands = params["demands"]
    capacities = params["capacities"]

    model = pyo.ConcreteModel()
    facilities = range(6)
    customers = range(9)

    model.y = pyo.Var(facilities, domain=pyo.Binary)
    model.x = pyo.Var(customers, facilities, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        fixed = sum(fixed_costs[j] * m.y[j] for j in facilities)
        shipping = sum(shipping_costs[i][j] * m.x[i, j] for i in customers for j in facilities)
        return fixed + shipping

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(m, i):
        return sum(m.x[i, j] for j in facilities) == demands[i]

    model.demand_con = pyo.Constraint(customers, rule=demand_rule)

    def capacity_rule(m, j):
        return sum(m.x[i, j] for i in customers) <= capacities[j] * m.y[j]

    model.capacity_con = pyo.Constraint(facilities, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}
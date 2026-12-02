import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    producer_capacity = params["producer_capacity"]
    contract_demand = params["contract_demand"]
    min_producers_per_contract = params["min_producers_per_contract"]
    unit_cost = params["unit_cost"]
    min_delivery_if_assigned = params["min_delivery_if_assigned"]

    n_producers = len(producer_capacity)
    n_contracts = len(contract_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def capacity_rule(m, i):
        return sum(m.x[i, j] for j in m.J) <= producer_capacity[i]
    model.capacity_limit = pyo.Constraint(model.I, rule=capacity_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in m.I) >= contract_demand[j]
    model.demand_req = pyo.Constraint(model.J, rule=demand_rule)

    def min_producers_rule(m, j):
        return sum(m.y[i, j] for i in m.I) >= min_producers_per_contract[j]
    model.min_producers_req = pyo.Constraint(model.J, rule=min_producers_rule)

    def min_delivery_rule(m, i, j):
        return m.x[i, j] >= min_delivery_if_assigned[i] * m.y[i, j]
    model.min_delivery_link = pyo.Constraint(model.I, model.J, rule=min_delivery_rule)

    def max_delivery_rule(m, i, j):
        return m.x[i, j] <= producer_capacity[i] * m.y[i, j]
    model.max_delivery_link = pyo.Constraint(model.I, model.J, rule=max_delivery_rule)

    def total_cost_rule(m):
        return sum(unit_cost[i][j] * m.x[i, j] for i in m.I for j in m.J)
    model.total_cost = pyo.Objective(rule=total_cost_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
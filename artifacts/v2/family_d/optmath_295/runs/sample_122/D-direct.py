import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    production_cost = params["production_cost"]
    producer_capacity = params["producer_capacity"]
    contract_demand = params["contract_demand"]
    min_contributors = params["min_contributors"]
    min_delivery_per_producer = params["min_delivery_per_producer"]

    n_producers = len(producer_capacity)
    n_contracts = len(contract_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(production_cost[i][j] * mod.x[i, j] for i in mod.I for j in mod.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def capacity_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.J) <= producer_capacity[i]
    model.capacity_con = pyo.Constraint(model.I, rule=capacity_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.I) >= contract_demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    def contributors_rule(mod, j):
        return sum(mod.y[i, j] for i in mod.I) >= min_contributors[j]
    model.contributors_con = pyo.Constraint(model.J, rule=contributors_rule)

    def min_del_rule(mod, i, j):
        return mod.x[i, j] >= min_delivery_per_producer[i] * mod.y[i, j]
    model.min_del_con = pyo.Constraint(model.I, model.J, rule=min_del_rule)

    def max_del_rule(mod, i, j):
        return mod.x[i, j] <= producer_capacity[i] * mod.y[i, j]
    model.max_del_con = pyo.Constraint(model.I, model.J, rule=max_del_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
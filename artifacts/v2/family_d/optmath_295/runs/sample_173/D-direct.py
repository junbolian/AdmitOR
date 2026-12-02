import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    producer_capacity = params["producer_capacity"]
    contract_demand = params["contract_demand"]
    min_producers_per_contract = params["min_producers_per_contract"]
    min_delivery_per_producer = params["min_delivery_per_producer"]
    production_cost = params["production_cost"]

    n_producers = len(producer_capacity)
    n_contracts = len(contract_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(production_cost[i][j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= producer_capacity[i]
    model.capacity_con = pyo.Constraint(model.I, rule=cap_rule)

    def dem_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) >= contract_demand[j]
    model.demand_con = pyo.Constraint(model.J, rule=dem_rule)

    def min_num_rule(mdl, j):
        return sum(mdl.y[i, j] for i in mdl.I) >= min_producers_per_contract
    model.min_producers_con = pyo.Constraint(model.J, rule=min_num_rule)

    def min_del_rule(mdl, i, j):
        return mdl.x[i, j] >= min_delivery_per_producer[i] * mdl.y[i, j]
    model.min_delivery_con = pyo.Constraint(model.I, model.J, rule=min_del_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= producer_capacity[i] * mdl.y[i, j]
    model.link_con = pyo.Constraint(model.I, model.J, rule=link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
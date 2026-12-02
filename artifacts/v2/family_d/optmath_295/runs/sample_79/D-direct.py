import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    demands = params["demands"]
    transport_cost = params["transport_cost"]
    route_capacity = params["route_capacity"]
    n_warehouses = len(supplies)
    n_stores = len(demands)
    model = pyo.ConcreteModel()
    model.W = pyo.RangeSet(0, n_warehouses - 1)
    model.S = pyo.RangeSet(0, n_stores - 1)
    model.ship = pyo.Var(model.W, model.S, domain=pyo.NonNegativeReals)

    def supply_rule(mdl, i):
        return sum(mdl.ship[i, j] for j in mdl.S) == supplies[i]
    model.supply_con = pyo.Constraint(model.W, rule=supply_rule)

    def demand_rule(mdl, j):
        return sum(mdl.ship[i, j] for i in mdl.W) == demands[j]
    model.demand_con = pyo.Constraint(model.S, rule=demand_rule)

    def cap_rule(mdl, i, j):
        return mdl.ship[i, j] <= route_capacity[i][j]
    model.cap_con = pyo.Constraint(model.W, model.S, rule=cap_rule)

    def obj_rule(mdl):
        return sum(transport_cost[i][j] * mdl.ship[i, j] for i in mdl.W for j in mdl.S)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}
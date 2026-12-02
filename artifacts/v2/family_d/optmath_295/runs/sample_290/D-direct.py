import pyomo.environ as pyo

def solve(params):
    model = pyo.ConcreteModel()
    F = range(6)
    C = range(12)
    fixed_cost = params["fixed_cost"]
    capacity = params["capacity"]
    demand = params["demand"]
    trans_cost = {(i, j): 0.0 for i in F for j in C}
    trans_cost[0, 0] = params["transport_cost_00"]
    trans_cost[1, 1] = params["transport_cost_11"]
    trans_cost[2, 2] = params["transport_cost_22"]
    trans_cost[3, 3] = params["transport_cost_33"]
    trans_cost[4, 4] = params["transport_cost_44"]
    trans_cost[5, 5] = params["transport_cost_55"]
    model.open = pyo.Var(F, domain=pyo.Binary)
    model.ship = pyo.Var(F, C, domain=pyo.NonNegativeReals)

    def objective_rule(mdl):
        return (sum(fixed_cost[i] * mdl.open[i] for i in F) +
                sum(trans_cost[i, j] * mdl.ship[i, j] for i in F for j in C))
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def demand_rule(mdl, j):
        return sum(mdl.ship[i, j] for i in F) == demand[j]
    model.demand_con = pyo.Constraint(C, rule=demand_rule)

    def capacity_rule(mdl, i):
        return sum(mdl.ship[i, j] for j in C) <= capacity[i] * mdl.open[i]
    model.capacity_con = pyo.Constraint(F, rule=capacity_rule)

    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
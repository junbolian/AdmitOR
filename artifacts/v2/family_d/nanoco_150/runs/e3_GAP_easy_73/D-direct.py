import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    packets = range(7)
    towers = ['T1', 'T2', 'T3']
    capacities = {
        'T1': params['capacity_T1'],
        'T2': params['capacity_T2'],
        'T3': params['capacity_T3'],
    }
    usages = {
        'T1': params['usage_T1'],
        'T2': params['usage_T2'],
        'T3': params['usage_T3'],
    }
    costs = {
        'T1': params['cost_T1'],
        'T2': params['cost_T2'],
        'T3': params['cost_T3'],
    }
    model.x = pyo.Var(packets, towers, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(costs[t][p] * mdl.x[p, t] for p in packets for t in towers)

    model.min_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def assign_rule(mdl, p):
        return sum(mdl.x[p, t] for t in towers) == 1

    model.assignment = pyo.Constraint(packets, rule=assign_rule)

    def bandwidth_rule(mdl, t):
        return sum(usages[t][p] * mdl.x[p, t] for p in packets) <= capacities[t]

    model.bandwidth = pyo.Constraint(towers, rule=bandwidth_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.min_cost))
    except Exception:
        return {'objective': None, 'status': 'infeasible or failed'}
    return {'objective': obj_val, 'status': 'optimal'}
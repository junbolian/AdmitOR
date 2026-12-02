import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_lines = len(params["fixed_cost"])
    n_ods = len(params["demand"])
    lines = range(n_lines)
    ods = range(n_ods)

    model.y = pyo.Var(lines, domain=pyo.Binary)
    model.freq = pyo.Var(lines, domain=pyo.NonNegativeReals)
    model.unmet = pyo.Var(ods, domain=pyo.NonNegativeReals)

    def objective_rule(m):
        fixed = sum(params["fixed_cost"][i] * m.y[i] for i in lines)
        oper = sum(params["operational_cost_per_freq"][i] * m.freq[i] for i in lines)
        pen = sum(params["penalty_unmet"][j] * m.unmet[j] for j in ods)
        return fixed + oper + pen
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def min_freq_rule(m, i):
        return m.freq[i] >= params["min_frequency"] * m.y[i]
    model.min_freq_con = pyo.Constraint(lines, rule=min_freq_rule)

    def max_freq_rule(m, i):
        return m.freq[i] <= params["max_frequency"] * m.y[i]
    model.max_freq_con = pyo.Constraint(lines, rule=max_freq_rule)

    def resource_rule(m):
        return sum(params["resource_usage_per_trip"][i] * m.freq[i] for i in lines) <= params["total_resource_budget"]
    model.resource_con = pyo.Constraint(rule=resource_rule)

    def cover_rule(m, j):
        cap = sum(params["capacity_per_trip"][i] * m.freq[i] for i in lines)
        return cap + m.unmet[j] >= params["demand"][j]
    model.cover_con = pyo.Constraint(ods, rule=cover_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    A = [0, 1, 2, 3, 4]
    model.A = pyo.Set(initialize=A)
    pairs = [(i, j) for i in A for j in A if i < j]
    model.P = pyo.Set(initialize=pairs, dimen=2)

    earliest = {i: params[f"earliest_{i}"] for i in A}
    latest = {i: params[f"latest_{i}"] for i in A}
    target = {i: params[f"target_{i}"] for i in A}
    early_cost = {i: params[f"early_cost_{i}"] for i in A}
    late_cost = {i: params[f"late_cost_{i}"] for i in A}
    sep = {(i, j): params[f"sep_{i}_{j}"] for i, j in pairs}

    model.t = pyo.Var(model.A, domain=pyo.Reals)
    model.early = pyo.Var(model.A, domain=pyo.NonNegativeReals)
    model.late = pyo.Var(model.A, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.P, domain=pyo.Binary)

    def obj_rule(m):
        return sum(early_cost[i] * m.early[i] + late_cost[i] * m.late[i] for i in A)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def earliest_rule(m, i):
        return m.t[i] >= earliest[i]
    model.earliest_con = pyo.Constraint(model.A, rule=earliest_rule)

    def latest_rule(m, i):
        return m.t[i] <= latest[i]
    model.latest_con = pyo.Constraint(model.A, rule=latest_rule)

    def dev_rule(m, i):
        return m.t[i] == target[i] - m.early[i] + m.late[i]
    model.dev_con = pyo.Constraint(model.A, rule=dev_rule)

    M = 1000

    def sep_before_rule(m, i, j):
        return m.t[j] >= m.t[i] + sep[i, j] - M * (1 - m.y[i, j])
    model.sep_before = pyo.Constraint(model.P, rule=sep_before_rule)

    def sep_after_rule(m, i, j):
        return m.t[i] >= m.t[j] + sep[i, j] - M * m.y[i, j]
    model.sep_after = pyo.Constraint(model.P, rule=sep_after_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'failed'}
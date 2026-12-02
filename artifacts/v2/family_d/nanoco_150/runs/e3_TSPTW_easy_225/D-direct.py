import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    tt = params["travel_time"]
    a = params["time_window_start"]
    b = params["time_window_end"]
    horizon = params["planning_horizon"]
    s = params["service_time"]
    n = 9
    nodes = range(n)
    customers = range(1, n)
    min_a = min(a)
    max_b = max(b)
    max_tt = max(tt[i][j] for i in nodes for j in nodes)
    max_s = max(s)
    M = max_b - min_a + max_tt + max_s + 1
    model = pyo.ConcreteModel()
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    model.dep = pyo.Var(bounds=(a[0], b[0]))
    model.ret = pyo.Var(bounds=(min_a, b[0]))
    model.t = pyo.Var(customers, bounds=lambda m, i: (a[i], b[i]))
    def obj_rule(m):
        return sum(tt[i][j] * m.x[i, j] for i in nodes for j in nodes if i != j)
    model.min_travel = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def fix_self(m, i):
        return m.x[i, i] == 0
    model.fix_self = pyo.Constraint(nodes, rule=fix_self)
    def out_degree(m, i):
        return sum(m.x[i, j] for j in nodes if j != i) == 1
    model.out_degree = pyo.Constraint(nodes, rule=out_degree)
    def in_degree(m, i):
        return sum(m.x[j, i] for j in nodes if j != i) == 1
    model.in_degree = pyo.Constraint(nodes, rule=in_degree)
    def time_cust(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.t[j] >= m.t[i] + s[i] + tt[i][j] - M * (1 - m.x[i, j])
    model.time_cust = pyo.Constraint(customers, customers, rule=time_cust)
    def time_from_depot(m, j):
        return m.t[j] >= m.dep + s[0] + tt[0][j] - M * (1 - m.x[0, j])
    model.time_from_depot = pyo.Constraint(customers, rule=time_from_depot)
    def time_to_depot(m, i):
        return m.ret >= m.t[i] + s[i] + tt[i][0] - M * (1 - m.x[i, 0])
    model.time_to_depot = pyo.Constraint(customers, rule=time_to_depot)
    model.duration_limit = pyo.Constraint(expr=model.ret - model.dep <= horizon)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.min_travel))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
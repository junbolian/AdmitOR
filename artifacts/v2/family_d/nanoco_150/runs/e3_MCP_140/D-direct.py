import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    durations = params["durations"]
    pairs = params["conflict_pairs"]
    N = 8
    model = pyo.ConcreteModel()
    model.start = pyo.Var(range(N), domain=pyo.NonNegativeReals)
    model.makespan = pyo.Var(domain=pyo.NonNegativeReals)
    model.objective = pyo.Objective(expr=model.makespan, sense=pyo.minimize)
    model.fit = pyo.Constraint(range(N), rule=lambda m, i: m.start[i] + durations[i] <= m.makespan)
    M = sum(durations)
    K = len(pairs)
    model.before = pyo.Var(range(K), domain=pyo.Binary)
    def c1(m, k):
        i, j = pairs[k]
        return m.start[i] + durations[i] <= m.start[j] + M * (1 - m.before[k])
    def c2(m, k):
        i, j = pairs[k]
        return m.start[j] + durations[j] <= m.start[i] + M * m.before[k]
    model.prec1 = pyo.Constraint(range(K), rule=c1)
    model.prec2 = pyo.Constraint(range(K), rule=c2)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
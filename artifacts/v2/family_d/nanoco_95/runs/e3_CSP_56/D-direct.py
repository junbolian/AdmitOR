import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
import itertools

def solve(params):
    segment_lengths = params["segment_lengths"]
    segment_demands = params["segment_demands"]
    standard_rebar_length = params["standard_rebar_length"]
    n_types = 3
    lengths = [float(segment_lengths[i]) for i in range(n_types)]
    demands = [segment_demands[i] for i in range(n_types)]
    S = float(standard_rebar_length)
    max_counts = []
    for i in range(n_types):
        if lengths[i] > 0:
            max_counts.append(int(S // lengths[i]))
        else:
            max_counts.append(0)
    patterns = []
    ranges = [range(mc + 1) for mc in max_counts]
    for counts in itertools.product(*ranges):
        total_len = sum(counts[j] * lengths[j] for j in range(n_types))
        if total_len <= S + 1e-6 and sum(counts) > 0:
            patterns.append(counts)
    model = pyo.ConcreteModel()
    model.pat_ids = pyo.Set(initialize=range(len(patterns)))
    model.x = pyo.Var(model.pat_ids, domain=pyo.NonNegativeIntegers)
    def demand_rule(mod, i):
        return pyo.quicksum(patterns[p][i] * mod.x[p] for p in mod.pat_ids) == demands[i]
    model.demand_const = pyo.Constraint(range(n_types), rule=demand_rule)
    model.obj = pyo.Objective(expr=pyo.quicksum(model.x[p] for p in model.pat_ids), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
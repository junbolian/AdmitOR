import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    num_assignments = params["num_assignments"]
    peak_capacity = params["peak_capacity"]
    amino_acid_capacity = params["amino_acid_capacity"]

    n_peaks = len(cost)
    n_aminos = len(cost[0]) if n_peaks > 0 else 0

    model = pyo.ConcreteModel()
    model.peaks = pyo.RangeSet(0, n_peaks - 1)
    model.aminos = pyo.RangeSet(0, n_aminos - 1)

    model.x = pyo.Var(model.peaks, model.aminos, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(cost[p][a] * mdl.x[p, a] for p in mdl.peaks for a in mdl.aminos)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def peak_limit_rule(mdl, p):
        return sum(mdl.x[p, a] for a in mdl.aminos) <= peak_capacity

    model.peak_limit = pyo.Constraint(model.peaks, rule=peak_limit_rule)

    def amino_limit_rule(mdl, a):
        return sum(mdl.x[p, a] for p in mdl.peaks) <= amino_acid_capacity

    model.amino_limit = pyo.Constraint(model.aminos, rule=amino_limit_rule)

    def cardinality_rule(mdl):
        return sum(mdl.x[p, a] for p in mdl.peaks for a in mdl.aminos) == num_assignments

    model.cardinality = pyo.Constraint(rule=cardinality_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n_peaks = int(params["num_peaks"])
    n_aa = int(params["num_amino_acids"])
    n_assign = params["num_assignments"]
    peaks = range(n_peaks)
    amino_acids = range(n_aa)
    cost = {
        (p, a): params[f"cost_peak{p}_aa{a}"]
        for p in peaks
        for a in amino_acids
    }
    model.x = pyo.Var(peaks, amino_acids, domain=pyo.Binary)

    def objective_rule(mod):
        return sum(cost[p, a] * mod.x[p, a] for p in peaks for a in amino_acids)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def peak_limit(mod, p):
        return sum(mod.x[p, a] for a in amino_acids) <= 1

    model.peak_limit = pyo.Constraint(peaks, rule=peak_limit)

    def aa_limit(mod, a):
        return sum(mod.x[p, a] for p in peaks) <= 1

    model.aa_limit = pyo.Constraint(amino_acids, rule=aa_limit)

    model.assign_count = pyo.Constraint(
        expr=sum(model.x[p, a] for p in peaks for a in amino_acids) == n_assign
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
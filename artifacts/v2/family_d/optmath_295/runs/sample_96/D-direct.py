import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    peaks = range(5)
    aas = range(6)
    cost = {(p, a): params[f"cost_peak{p}_aa{a}"] for p in peaks for a in aas}
    model.x = pyo.Var(peaks, aas, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(cost[p, a] * model.x[p, a] for p in peaks for a in aas),
        sense=pyo.minimize,
    )
    model.peak_at_most_one = pyo.Constraint(
        peaks, rule=lambda m, p: sum(m.x[p, a] for a in aas) <= 1
    )
    model.aa_at_most_one = pyo.Constraint(
        aas, rule=lambda m, a: sum(m.x[p, a] for p in peaks) <= 1
    )
    model.exact_assignments = pyo.Constraint(
        expr=sum(model.x[p, a] for p in peaks for a in aas)
        == params["num_assignments_required"]
    )
    model.noe_p1aa1_p2aa0 = pyo.Constraint(
        expr=model.x[1, 1] + model.x[2, 0]
        <= params["noe_pair_p1aa1_p2aa0_rhs"]
    )
    model.noe_p1aa3_p2aa0 = pyo.Constraint(
        expr=model.x[1, 3] + model.x[2, 0]
        <= params["noe_pair_p1aa3_p2aa0_rhs"]
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}
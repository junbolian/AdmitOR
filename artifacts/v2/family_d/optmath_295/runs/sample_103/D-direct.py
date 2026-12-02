import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["cost"]
    num_assignments = params["num_assignments"]
    num_peaks = params["num_peaks"]
    num_amino_acids = params["num_amino_acids"]

    model = pyo.ConcreteModel()
    model.peaks = pyo.RangeSet(0, num_peaks - 1)
    model.aminos = pyo.RangeSet(0, num_amino_acids - 1)
    model.x = pyo.Var(model.peaks, model.aminos, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost[p][a] * model.x[p, a] for p in model.peaks for a in model.aminos),
        sense=pyo.minimize,
    )

    model.peak_limit = pyo.Constraint(
        model.peaks,
        rule=lambda mdl, p: sum(mdl.x[p, a] for a in mdl.aminos) <= 1,
    )
    model.amino_limit = pyo.Constraint(
        model.aminos,
        rule=lambda mdl, a: sum(mdl.x[p, a] for p in mdl.peaks) <= 1,
    )
    model.exact_count = pyo.Constraint(
        expr=sum(model.x[p, a] for p in model.peaks for a in model.aminos) == num_assignments
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
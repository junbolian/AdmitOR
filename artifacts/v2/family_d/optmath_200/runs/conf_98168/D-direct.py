import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    Peaks = [0, 1, 2, 3]
    AAs = [0, 1, 2, 3, 4]
    cost = {(p, a): params[f"cost_peak{p}_aa{a}"] for p in Peaks for a in AAs}

    model.x = pyo.Var(Peaks, AAs, domain=pyo.Binary)

    def obj_rule(m):
        return sum(cost[p, a] * m.x[p, a] for p in Peaks for a in AAs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def peak_limit(m, p):
        return sum(m.x[p, a] for a in AAs) <= 1
    model.peak_limit = pyo.Constraint(Peaks, rule=peak_limit)

    def aa_limit(m, a):
        return sum(m.x[p, a] for p in Peaks) <= 1
    model.aa_limit = pyo.Constraint(AAs, rule=aa_limit)

    model.exact_count = pyo.Constraint(
        expr=sum(model.x[p, a] for p in Peaks for a in AAs) == params["num_assignments_required"]
    )

    # NOE pairwise exclusions stated in the problem
    model.noe_p0a0_p1a2 = pyo.Constraint(expr=model.x[0, 0] + model.x[1, 2] <= 1)
    model.noe_p0a0_p1a3 = pyo.Constraint(expr=model.x[0, 0] + model.x[1, 3] <= 1)
    model.noe_p0a0_p1a4 = pyo.Constraint(expr=model.x[0, 0] + model.x[1, 4] <= 1)
    model.noe_p0a1_p1a2 = pyo.Constraint(expr=model.x[0, 1] + model.x[1, 2] <= 1)
    model.noe_p0a1_p1a3 = pyo.Constraint(expr=model.x[0, 1] + model.x[1, 3] <= 1)
    model.noe_p0a1_p1a4 = pyo.Constraint(expr=model.x[0, 1] + model.x[1, 4] <= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
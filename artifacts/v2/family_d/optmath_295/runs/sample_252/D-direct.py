import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    peak_count = params["peak_count"]
    amino_acid_count = params["amino_acid_count"]
    required_assignments = params["required_assignments"]
    cost_matrix = params["cost_matrix"]
    noe_pairs = params["noe_pairs"]

    model = pyo.ConcreteModel()
    model.P = pyo.RangeSet(0, peak_count - 1)
    model.A = pyo.RangeSet(0, amino_acid_count - 1)
    model.x = pyo.Var(model.P, model.A, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(cost_matrix[p][a] * mdl.x[p, a] for p in mdl.P for a in mdl.A)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def peak_rule(mdl, p):
        return sum(mdl.x[p, a] for a in mdl.A) <= 1
    model.peak_limit = pyo.Constraint(model.P, rule=peak_rule)

    def amino_rule(mdl, a):
        return sum(mdl.x[p, a] for p in mdl.P) <= 1
    model.amino_limit = pyo.Constraint(model.A, rule=amino_rule)

    def total_rule(mdl):
        return sum(mdl.x[p, a] for p in mdl.P for a in mdl.A) == required_assignments
    model.total_assign = pyo.Constraint(rule=total_rule)

    n_noe = len(noe_pairs)

    def noe_rule(mdl, k):
        pa, aa, pb, ab = noe_pairs[k]
        return mdl.x[pa, aa] + mdl.x[pb, ab] <= 1
    model.noe_limit = pyo.Constraint(range(n_noe), rule=noe_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
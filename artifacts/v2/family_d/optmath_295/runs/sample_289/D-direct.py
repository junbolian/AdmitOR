import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    assignment_cost = params["assignment_cost"]
    num_assignments_required = params["num_assignments_required"]
    num_peaks = params["num_peaks"]
    num_amino_acids = params["num_amino_acids"]

    model = pyo.ConcreteModel()
    model.peaks = pyo.RangeSet(0, num_peaks - 1)
    model.aminos = pyo.RangeSet(0, num_amino_acids - 1)
    model.assign = pyo.Var(model.peaks, model.aminos, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(assignment_cost[p][a] * mdl.assign[p, a] for p in mdl.peaks for a in mdl.aminos)
    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def one_peak_rule(mdl, p):
        return sum(mdl.assign[p, a] for a in mdl.aminos) <= 1
    model.one_per_peak = pyo.Constraint(model.peaks, rule=one_peak_rule)

    def one_amino_rule(mdl, a):
        return sum(mdl.assign[p, a] for p in mdl.peaks) <= 1
    model.one_per_amino = pyo.Constraint(model.aminos, rule=one_amino_rule)

    def exact_num_rule(mdl):
        return sum(mdl.assign[p, a] for p in mdl.peaks for a in mdl.aminos) == num_assignments_required
    model.exact_assignments = pyo.Constraint(rule=exact_num_rule)

    model.noe_p0a0_p3a3 = pyo.Constraint(expr=model.assign[0, 0] + model.assign[3, 3] <= 1)
    model.noe_p0a0_p3a4 = pyo.Constraint(expr=model.assign[0, 0] + model.assign[3, 4] <= 1)
    model.noe_p0a1_p3a3 = pyo.Constraint(expr=model.assign[0, 1] + model.assign[3, 3] <= 1)
    model.noe_p0a1_p3a4 = pyo.Constraint(expr=model.assign[0, 1] + model.assign[3, 4] <= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
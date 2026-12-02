import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    exams = list(range(8))
    allowable = [params[f"allowable_slots_exam{e}"] for e in exams]
    assign_pairs = [(e, s) for e in exams for s in allowable[e]]
    model.ES = pyo.Set(initialize=assign_pairs, dimen=2)
    model.x = pyo.Var(model.ES, domain=pyo.Binary)
    model.T = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.T, sense=pyo.minimize)

    def one_slot_rule(m, e):
        return sum(m.x[e, s] for s in allowable[e]) == 1
    model.one_slot = pyo.Constraint(exams, rule=one_slot_rule)

    model.conflict_cons = pyo.ConstraintList()
    for pair in params["conflict_pairs"]:
        e1, e2 = pair
        for s in set(allowable[e1]) & set(allowable[e2]):
            model.conflict_cons.add(model.x[e1, s] + model.x[e2, s] <= 1)

    model.time_cons = pyo.ConstraintList()
    for e, s in assign_pairs:
        model.time_cons.add(model.T >= s * model.x[e, s])

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
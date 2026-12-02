import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    P = range(4)
    C = range(5)
    pref = {
        (0, 2): 1, (0, 4): 1,
        (2, 0): 1, (2, 4): 1,
        (3, 0): 1, (3, 4): 1,
    }
    model.x = pyo.Var(P, C, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(model.x[p, c] for p in P for c in C),
        sense=pyo.maximize,
    )

    def participant_limit(mdl, p):
        return sum(mdl.x[p, c] for c in C) <= 1

    model.participant_con = pyo.Constraint(P, rule=participant_limit)

    def car_limit(mdl, c):
        return sum(mdl.x[p, c] for p in P) <= 1

    model.car_con = pyo.Constraint(C, rule=car_limit)

    def preference_limit(mdl, p, c):
        return mdl.x[p, c] <= pref.get((p, c), 0)

    model.pref_con = pyo.Constraint(P, C, rule=preference_limit)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
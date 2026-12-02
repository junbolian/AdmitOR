import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_participants = params["num_participants"]
    num_cars = params["num_cars"]
    preferences = params["preferences"]

    model = pyo.ConcreteModel()

    pair_set = set()
    part_prefs = [[] for _ in range(num_participants)]
    car_interests = [[] for _ in range(num_cars)]
    for p in range(num_participants):
        for c in preferences[p]:
            if (p, c) not in pair_set:
                pair_set.add((p, c))
                part_prefs[p].append(c)
                car_interests[c].append(p)

    model.pairs = pyo.Set(initialize=pair_set, dimen=2)
    model.x = pyo.Var(model.pairs, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.x[p, c] for p, c in pair_set),
        sense=pyo.maximize,
    )

    def participant_rule(m, p):
        cs = part_prefs[p]
        if not cs:
            return pyo.Constraint.Skip
        return sum(m.x[p, c] for c in cs) <= 1

    model.participant_limit = pyo.Constraint(range(num_participants), rule=participant_rule)

    def car_rule(m, c):
        ps = car_interests[c]
        if not ps:
            return pyo.Constraint.Skip
        return sum(m.x[p, c] for p in ps) <= 1

    model.car_limit = pyo.Constraint(range(num_cars), rule=car_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
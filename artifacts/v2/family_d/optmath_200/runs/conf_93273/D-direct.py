import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    pairs = [
        (0, 0), (0, 5), (0, 6),
        (2, 1), (2, 3), (2, 6),
        (3, 1), (3, 5), (3, 6),
        (4, 3),
        (5, 0), (5, 6),
        (6, 0),
    ]
    model.PAIRS = pyo.Set(initialize=pairs, dimen=2)
    model.assign = pyo.Var(model.PAIRS, domain=pyo.Binary)

    elig = {
        (0, 0): params["participant_0_pref_car_0"],
        (0, 5): params["participant_0_pref_car_5"],
        (0, 6): params["participant_0_pref_car_6"],
        (2, 1): params["participant_2_pref_car_1"],
        (2, 3): params["participant_2_pref_car_3"],
        (2, 6): params["participant_2_pref_car_6"],
        (3, 1): params["participant_3_pref_car_1"],
        (3, 5): params["participant_3_pref_car_5"],
        (3, 6): params["participant_3_pref_car_6"],
        (4, 3): params["participant_4_pref_car_3"],
        (5, 0): params["participant_5_pref_car_0"],
        (5, 6): params["participant_5_pref_car_6"],
        (6, 0): params["participant_6_pref_car_0"],
    }

    def elig_rule(m, p, c):
        return m.assign[p, c] <= elig[p, c]

    model.eligibility = pyo.Constraint(model.PAIRS, rule=elig_rule)

    part_ids = [0, 2, 3, 4, 5, 6]

    def part_rule(m, p):
        return sum(m.assign[pp, cc] for (pp, cc) in pairs if pp == p) <= params["participant_capacity"]

    model.participant_limit = pyo.Constraint(part_ids, rule=part_rule)

    car_ids = [0, 1, 3, 5, 6]

    def car_rule(m, c):
        return sum(m.assign[pp, cc] for (pp, cc) in pairs if cc == c) <= params["car_capacity"]

    model.car_limit = pyo.Constraint(car_ids, rule=car_rule)

    model.total_assignments = pyo.Objective(
        expr=params["assignment_value"] * sum(model.assign[p, c] for (p, c) in pairs),
        sense=pyo.maximize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_assignments))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
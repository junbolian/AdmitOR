import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    pair_list = [
        (0, 4), (0, 6),
        (1, 1), (1, 5),
        (2, 0), (2, 2), (2, 6),
        (3, 1), (3, 5),
        (4, 4), (4, 6),
        (5, 0), (5, 4), (5, 5),
    ]
    pref_name = {
        (0, 4): "preference_0_4",
        (0, 6): "preference_0_6",
        (1, 1): "preference_1_1",
        (1, 5): "preference_1_5",
        (2, 0): "preference_2_0",
        (2, 2): "preference_2_2",
        (2, 6): "preference_2_6",
        (3, 1): "preference_3_1",
        (3, 5): "preference_3_5",
        (4, 4): "preference_4_4",
        (4, 6): "preference_4_6",
        (5, 0): "preference_5_0",
        (5, 4): "preference_5_4",
        (5, 5): "preference_5_5",
    }
    model.pairs = pyo.Set(initialize=pair_list)
    model.x = pyo.Var(model.pairs, domain=pyo.Binary)

    def pref_rule(m, p, c):
        return m.x[p, c] <= params[pref_name[(p, c)]]
    model.pref_con = pyo.Constraint(model.pairs, rule=pref_rule)

    def part_rule(m, p):
        rel = [c for (pp, c) in pair_list if pp == p]
        return sum(m.x[p, c] for c in rel) <= params["participant_capacity"]
    model.part_con = pyo.Constraint(range(6), rule=part_rule)

    def car_rule(m, c):
        rel = [p for (p, cc) in pair_list if cc == c]
        if len(rel) == 0:
            return pyo.Constraint.Skip
        return sum(m.x[p, c] for p in rel) <= params["car_capacity"]
    model.car_con = pyo.Constraint(range(7), rule=car_rule)

    def obj_rule(m):
        return sum(m.x[p, c] for (p, c) in pair_list)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except ValueError:
        return {'objective': None, 'status': 'infeasible'}
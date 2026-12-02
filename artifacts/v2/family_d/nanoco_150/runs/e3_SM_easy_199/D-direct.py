import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    men_preferences = params["men_preferences"]
    women_preferences = params["women_preferences"]
    num_men = params["num_men"]
    num_women = params["num_women"]

    men = range(num_men)
    women = range(num_women)

    rank_m = [[0] * num_women for _ in men]
    for m in men:
        for pos, w in enumerate(men_preferences[m]):
            rank_m[m][w] = pos

    rank_w = [[0] * num_men for _ in women]
    for w in women:
        for pos, m in enumerate(women_preferences[w]):
            rank_w[w][m] = pos

    model = pyo.ConcreteModel()
    model.x = pyo.Var(men, women, domain=pyo.Binary)

    def obj_rule(model):
        return sum(
            (rank_m[m][w] + rank_w[w][m]) * model.x[m, w]
            for m in men for w in women
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def man_match(model, m):
        return sum(model.x[m, w] for w in women) == 1

    model.man_con = pyo.Constraint(men, rule=man_match)

    def woman_match(model, w):
        return sum(model.x[m, w] for m in men) == 1

    model.woman_con = pyo.Constraint(women, rule=woman_match)

    def stability_rule(model, m, w):
        better_or_eq_w = [wp for wp in women if rank_m[m][wp] <= rank_m[m][w]]
        better_or_eq_m = [mp for mp in men if rank_w[w][mp] <= rank_w[w][m]]
        return (
            sum(model.x[m, wp] for wp in better_or_eq_w)
            + sum(model.x[mp, w] for mp in better_or_eq_m)
            >= 1
        )

    model.stability = pyo.Constraint(men, women, rule=stability_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
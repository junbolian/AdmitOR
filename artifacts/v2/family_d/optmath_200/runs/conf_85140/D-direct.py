import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dispersion_scores = params["dispersion_scores"]
    facilities_to_select = params["facilities_to_select"]
    num_facilities = params["num_facilities"]

    model = pyo.ConcreteModel()

    facilities = range(num_facilities)
    pair_list = [(i, j) for i in facilities for j in facilities if i != j]
    score = {pair_list[k]: dispersion_scores[k] for k in range(len(pair_list))}

    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.x = pyo.Var(facilities, domain=pyo.Binary)
    model.y = pyo.Var(model.pairs, domain=pyo.Binary)

    def obj_rule(m):
        return sum(score[i, j] * m.y[i, j] for i, j in pair_list)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def select_rule(m):
        return sum(m.x[i] for i in facilities) == facilities_to_select

    model.select_facilities = pyo.Constraint(rule=select_rule)

    def active_first(m, i, j):
        return m.y[i, j] <= m.x[i]

    model.pair_requires_first = pyo.Constraint(model.pairs, rule=active_first)

    def active_second(m, i, j):
        return m.y[i, j] <= m.x[j]

    model.pair_requires_second = pyo.Constraint(model.pairs, rule=active_second)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible/failed'}
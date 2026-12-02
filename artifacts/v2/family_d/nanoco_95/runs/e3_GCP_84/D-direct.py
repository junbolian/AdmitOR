import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = 12
    nodes = pyo.RangeSet(0, N - 1)
    colors = pyo.RangeSet(0, N - 1)
    edge_list = [
        (4, 9), (3, 7), (3, 10), (5, 7), (2, 11), (1, 9), (6, 8), (4, 5),
        (4, 8), (0, 1), (0, 7), (2, 4), (10, 11), (0, 4), (0, 10), (2, 7),
        (1, 5), (6, 7), (6, 10), (4, 7), (3, 8), (0, 9), (8, 10), (1, 7), (2, 6)
    ]
    model.edges = pyo.Set(initialize=edge_list, dimen=2)
    model.x = pyo.Var(nodes, colors, domain=pyo.Binary)
    model.y = pyo.Var(colors, domain=pyo.Binary)

    def obj_rule(m):
        return sum(m.y[c] for c in colors)
    model.num_types = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_color_rule(m, i):
        return sum(m.x[i, c] for c in colors) == 1
    model.one_color = pyo.Constraint(nodes, rule=one_color_rule)

    def differ_rule(m, i, j, c):
        return m.x[i, c] + m.x[j, c] <= 1
    model.differ = pyo.Constraint(model.edges, colors, rule=differ_rule)

    def color_used_rule(m, i, c):
        return m.x[i, c] <= m.y[c]
    model.color_used = pyo.Constraint(nodes, colors, rule=color_used_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.num_types))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}
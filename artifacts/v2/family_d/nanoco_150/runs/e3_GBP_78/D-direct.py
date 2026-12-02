import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    W = params["frame_width"]
    H = params["frame_height"]
    widths = params["array_widths"]
    heights = params["array_heights"]
    n = len(widths)
    items = list(range(n))
    frames = list(range(n))
    pairs = [(i, j) for i in items for j in items if i < j]

    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=items)
    model.F = pyo.Set(initialize=frames)
    model.P = pyo.Set(initialize=pairs, dimen=2)

    model.x = pyo.Var(model.I, model.F, domain=pyo.Binary)
    model.y = pyo.Var(model.F, domain=pyo.Binary)
    model.left = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.bottom = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.dx1 = pyo.Var(model.P, domain=pyo.Binary)
    model.dx2 = pyo.Var(model.P, domain=pyo.Binary)
    model.dy1 = pyo.Var(model.P, domain=pyo.Binary)
    model.dy2 = pyo.Var(model.P, domain=pyo.Binary)

    model.obj = pyo.Objective(expr=sum(model.y[f] for f in model.F), sense=pyo.minimize)

    def assign_rule(m, i):
        return sum(m.x[i, f] for f in m.F) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)

    def use_rule(m, i, f):
        return m.y[f] >= m.x[i, f]
    model.use = pyo.Constraint(model.I, model.F, rule=use_rule)

    def left_bound_rule(m, i):
        return m.left[i] + widths[i] <= W
    model.left_bound = pyo.Constraint(model.I, rule=left_bound_rule)

    def bottom_bound_rule(m, i):
        return m.bottom[i] + heights[i] <= H
    model.bottom_bound = pyo.Constraint(model.I, rule=bottom_bound_rule)

    Mw = W
    Mh = H

    def sep_x1_rule(m, i, j):
        return m.left[i] + widths[i] <= m.left[j] + Mw * (1 - m.dx1[i, j])
    model.sep_x1 = pyo.Constraint(model.P, rule=sep_x1_rule)

    def sep_x2_rule(m, i, j):
        return m.left[j] + widths[j] <= m.left[i] + Mw * (1 - m.dx2[i, j])
    model.sep_x2 = pyo.Constraint(model.P, rule=sep_x2_rule)

    def sep_y1_rule(m, i, j):
        return m.bottom[i] + heights[i] <= m.bottom[j] + Mh * (1 - m.dy1[i, j])
    model.sep_y1 = pyo.Constraint(model.P, rule=sep_y1_rule)

    def sep_y2_rule(m, i, j):
        return m.bottom[j] + heights[j] <= m.bottom[i] + Mh * (1 - m.dy2[i, j])
    model.sep_y2 = pyo.Constraint(model.P, rule=sep_y2_rule)

    def force_rule(m, i, j, f):
        return (m.dx1[i, j] + m.dx2[i, j] + m.dy1[i, j] + m.dy2[i, j]
                >= m.x[i, f] + m.x[j, f] - 1)
    model.force = pyo.Constraint(model.P, model.F, rule=force_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
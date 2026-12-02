import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    hide_width = params["hide_width"]
    hide_height = params["hide_height"]
    patch_widths = params["patch_widths"]
    patch_heights = params["patch_heights"]
    n = len(patch_widths)
    model = pyo.ConcreteModel()
    model.P = pyo.Set(initialize=range(n))
    model.H = pyo.Set(initialize=range(n))
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    model.PAIRS = pyo.Set(initialize=pairs, dimen=2)
    model.assign = pyo.Var(model.P, model.H, domain=pyo.Binary)
    model.use = pyo.Var(model.H, domain=pyo.Binary)
    model.x = pyo.Var(model.P, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.P, domain=pyo.NonNegativeReals)
    model.b_left = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.b_right = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.b_below = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.b_above = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.use[h] for h in model.H), sense=pyo.minimize)

    def one_hide_rule(m, i):
        return sum(m.assign[i, h] for h in m.H) == 1
    model.one_hide = pyo.Constraint(model.P, rule=one_hide_rule)

    def link_use_rule(m, i, h):
        return m.assign[i, h] <= m.use[h]
    model.link_use = pyo.Constraint(model.P, model.H, rule=link_use_rule)

    def width_fit_rule(m, i):
        return m.x[i] + patch_widths[i] <= hide_width
    model.width_fit = pyo.Constraint(model.P, rule=width_fit_rule)

    def height_fit_rule(m, i):
        return m.y[i] + patch_heights[i] <= hide_height
    model.height_fit = pyo.Constraint(model.P, rule=height_fit_rule)

    def left_rule(m, i, j):
        return m.x[i] + patch_widths[i] <= m.x[j] + hide_width * (1 - m.b_left[i, j])
    model.left_sep = pyo.Constraint(model.PAIRS, rule=left_rule)

    def right_rule(m, i, j):
        return m.x[j] + patch_widths[j] <= m.x[i] + hide_width * (1 - m.b_right[i, j])
    model.right_sep = pyo.Constraint(model.PAIRS, rule=right_rule)

    def below_rule(m, i, j):
        return m.y[i] + patch_heights[i] <= m.y[j] + hide_height * (1 - m.b_below[i, j])
    model.below_sep = pyo.Constraint(model.PAIRS, rule=below_rule)

    def above_rule(m, i, j):
        return m.y[j] + patch_heights[j] <= m.y[i] + hide_height * (1 - m.b_above[i, j])
    model.above_sep = pyo.Constraint(model.PAIRS, rule=above_rule)

    def no_overlap_rule(m, i, j, h):
        return m.assign[i, h] + m.assign[j, h] <= 1 + (
            m.b_left[i, j] + m.b_right[i, j] + m.b_below[i, j] + m.b_above[i, j]
        )
    model.no_overlap = pyo.Constraint(model.PAIRS, model.H, rule=no_overlap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
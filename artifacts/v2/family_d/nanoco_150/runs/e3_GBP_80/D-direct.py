import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    W = params["wafer_width"]
    H = params["wafer_height"]
    widths = [
        params["ic1_width"],
        params["ic2_width"],
        params["ic3_width"],
        params["ic4_width"],
        params["ic5_width"],
    ]
    heights = [
        params["ic1_height"],
        params["ic2_height"],
        params["ic3_height"],
        params["ic4_height"],
        params["ic5_height"],
    ]
    n_items = 5
    n_bins = 5
    model = pyo.ConcreteModel()
    model.ITEMS = pyo.RangeSet(0, n_items - 1)
    model.BINS = pyo.RangeSet(0, n_bins - 1)
    model.assign = pyo.Var(model.ITEMS, model.BINS, domain=pyo.Binary)
    model.used = pyo.Var(model.BINS, domain=pyo.Binary)
    model.pos_x = pyo.Var(model.ITEMS, domain=pyo.NonNegativeReals)
    model.pos_y = pyo.Var(model.ITEMS, domain=pyo.NonNegativeReals)
    pair_list = [(i, j) for i in range(n_items) for j in range(i + 1, n_items)]
    model.PAIRS = pyo.Set(initialize=pair_list, dimen=2)
    model.left = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.right = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.below = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.above = pyo.Var(model.PAIRS, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.used[b] for b in model.BINS), sense=pyo.minimize)

    def one_bin_rule(mod, i):
        return sum(mod.assign[i, b] for b in mod.BINS) == 1
    model.one_bin = pyo.Constraint(model.ITEMS, rule=one_bin_rule)

    def bin_used_rule(mod, i, b):
        return mod.used[b] >= mod.assign[i, b]
    model.bin_used = pyo.Constraint(model.ITEMS, model.BINS, rule=bin_used_rule)

    def x_upper_rule(mod, i):
        return mod.pos_x[i] <= W - widths[i]
    model.x_upper = pyo.Constraint(model.ITEMS, rule=x_upper_rule)

    def y_upper_rule(mod, i):
        return mod.pos_y[i] <= H - heights[i]
    model.y_upper = pyo.Constraint(model.ITEMS, rule=y_upper_rule)

    big_m = max(W, H)

    def left_sep_rule(mod, i, j):
        return mod.pos_x[i] + widths[i] <= mod.pos_x[j] + big_m * (1 - mod.left[i, j])
    model.left_sep = pyo.Constraint(model.PAIRS, rule=left_sep_rule)

    def right_sep_rule(mod, i, j):
        return mod.pos_x[j] + widths[j] <= mod.pos_x[i] + big_m * (1 - mod.right[i, j])
    model.right_sep = pyo.Constraint(model.PAIRS, rule=right_sep_rule)

    def below_sep_rule(mod, i, j):
        return mod.pos_y[i] + heights[i] <= mod.pos_y[j] + big_m * (1 - mod.below[i, j])
    model.below_sep = pyo.Constraint(model.PAIRS, rule=below_sep_rule)

    def above_sep_rule(mod, i, j):
        return mod.pos_y[j] + heights[j] <= mod.pos_y[i] + big_m * (1 - mod.above[i, j])
    model.above_sep = pyo.Constraint(model.PAIRS, rule=above_sep_rule)

    def force_sep_rule(mod, i, j, b):
        return (mod.left[i, j] + mod.right[i, j] + mod.below[i, j] + mod.above[i, j]
                >= mod.assign[i, b] + mod.assign[j, b] - 1)
    model.force_sep = pyo.Constraint(model.PAIRS, model.BINS, rule=force_sep_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
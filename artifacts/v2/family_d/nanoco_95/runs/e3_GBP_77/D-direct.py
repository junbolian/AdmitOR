import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    W = params["sheet_width"]
    H = params["sheet_height"]
    pw = params["part_widths"]
    ph = params["part_heights"]
    n = len(pw)
    max_sheets = n
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.K = pyo.RangeSet(0, max_sheets - 1)
    model.P = pyo.Set(dimen=2, initialize=[(i, j) for i in range(n) for j in range(i + 1, n)])
    model.assign = pyo.Var(model.I, model.K, domain=pyo.Binary)
    model.used = pyo.Var(model.K, domain=pyo.Binary)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.left = pyo.Var(model.P, domain=pyo.Binary)
    model.right = pyo.Var(model.P, domain=pyo.Binary)
    model.below = pyo.Var(model.P, domain=pyo.Binary)
    model.above = pyo.Var(model.P, domain=pyo.Binary)

    def one_sheet(mod, i):
        return sum(mod.assign[i, k] for k in mod.K) == 1
    model.one_sheet = pyo.Constraint(model.I, rule=one_sheet)

    def sheet_used(mod, k):
        return sum(mod.assign[i, k] for i in mod.I) <= n * mod.used[k]
    model.sheet_used = pyo.Constraint(model.K, rule=sheet_used)

    def x_bound(mod, i):
        return mod.x[i] + pw[i] <= W
    model.x_bound = pyo.Constraint(model.I, rule=x_bound)

    def y_bound(mod, i):
        return mod.y[i] + ph[i] <= H
    model.y_bound = pyo.Constraint(model.I, rule=y_bound)

    def left_rule(mod, i, j):
        return mod.x[i] + pw[i] <= mod.x[j] + W * (1 - mod.left[i, j])
    model.left_con = pyo.Constraint(model.P, rule=left_rule)

    def right_rule(mod, i, j):
        return mod.x[j] + pw[j] <= mod.x[i] + W * (1 - mod.right[i, j])
    model.right_con = pyo.Constraint(model.P, rule=right_rule)

    def below_rule(mod, i, j):
        return mod.y[i] + ph[i] <= mod.y[j] + H * (1 - mod.below[i, j])
    model.below_con = pyo.Constraint(model.P, rule=below_rule)

    def above_rule(mod, i, j):
        return mod.y[j] + ph[j] <= mod.y[i] + H * (1 - mod.above[i, j])
    model.above_con = pyo.Constraint(model.P, rule=above_rule)

    def no_overlap(mod, i, j, k):
        return (mod.left[i, j] + mod.right[i, j] + mod.below[i, j] + mod.above[i, j]
                >= mod.assign[i, k] + mod.assign[j, k] - 1)
    model.no_overlap = pyo.Constraint(model.P, model.K, rule=no_overlap)

    model.obj = pyo.Objective(expr=sum(model.used[k] for k in model.K), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    sheet_width = params["sheet_width"]
    sheet_length = params["sheet_length"]
    widths = params["billboard_widths"]
    heights = params["billboard_heights"]
    n = len(widths)
    m = n
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.K = pyo.RangeSet(0, m - 1)
    model.pairs = pyo.Set(initialize=[(i, j) for i in range(n) for j in range(i + 1, n)], dimen=2)
    model.z = pyo.Var(model.I, model.K, domain=pyo.Binary)
    model.x = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.u = pyo.Var(model.K, domain=pyo.Binary)
    model.left = pyo.Var(model.pairs, domain=pyo.Binary)
    model.right = pyo.Var(model.pairs, domain=pyo.Binary)
    model.below = pyo.Var(model.pairs, domain=pyo.Binary)
    model.above = pyo.Var(model.pairs, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.u[k] for k in model.K), sense=pyo.minimize)
    def assign_rule(m, i):
        return sum(m.z[i, k] for k in m.K) == 1
    model.assign = pyo.Constraint(model.I, rule=assign_rule)
    def use_rule(m, i, k):
        return m.u[k] >= m.z[i, k]
    model.use = pyo.Constraint(model.I, model.K, rule=use_rule)
    def x_bound_rule(m, i):
        return m.x[i] + widths[i] <= sheet_width
    model.x_bound = pyo.Constraint(model.I, rule=x_bound_rule)
    def y_bound_rule(m, i):
        return m.y[i] + heights[i] <= sheet_length
    model.y_bound = pyo.Constraint(model.I, rule=y_bound_rule)
    def left_rule(m, i, j):
        return m.x[i] + widths[i] <= m.x[j] + sheet_width * (1 - m.left[i, j])
    model.left_con = pyo.Constraint(model.pairs, rule=left_rule)
    def right_rule(m, i, j):
        return m.x[j] + widths[j] <= m.x[i] + sheet_width * (1 - m.right[i, j])
    model.right_con = pyo.Constraint(model.pairs, rule=right_rule)
    def below_rule(m, i, j):
        return m.y[i] + heights[i] <= m.y[j] + sheet_length * (1 - m.below[i, j])
    model.below_con = pyo.Constraint(model.pairs, rule=below_rule)
    def above_rule(m, i, j):
        return m.y[j] + heights[j] <= m.y[i] + sheet_length * (1 - m.above[i, j])
    model.above_con = pyo.Constraint(model.pairs, rule=above_rule)
    def no_overlap_rule(m, i, j, k):
        return (m.left[i, j] + m.right[i, j] + m.below[i, j] + m.above[i, j]
                >= m.z[i, k] + m.z[j, k] - 1)
    model.no_overlap = pyo.Constraint(model.pairs, model.K, rule=no_overlap_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
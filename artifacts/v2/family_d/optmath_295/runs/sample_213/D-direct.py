import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = params["num_locations"]
    k = params["num_facilities_to_select"]
    w_flat = params["dispersion_weights"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    def pairs_init(m):
        return [(i, j) for i in m.I for j in m.I if i != j]

    model.P = pyo.Set(initialize=pairs_init, dimen=2)
    model.y = pyo.Var(model.P, domain=pyo.Binary)

    def obj_rule(m):
        return sum(w_flat[i * n + j] * m.y[i, j] for (i, j) in m.P)

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    def select_rule(m):
        return sum(m.x[i] for i in m.I) == k

    model.select = pyo.Constraint(rule=select_rule)

    def y_le_xi_rule(m, i, j):
        return m.y[i, j] <= m.x[i]

    model.y_le_xi = pyo.Constraint(model.P, rule=y_le_xi_rule)

    def y_le_xj_rule(m, i, j):
        return m.y[i, j] <= m.x[j]

    model.y_le_xj = pyo.Constraint(model.P, rule=y_le_xj_rule)

    def y_ge_rule(m, i, j):
        return m.y[i, j] >= m.x[i] + m.x[j] - 1

    model.y_ge = pyo.Constraint(model.P, rule=y_ge_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
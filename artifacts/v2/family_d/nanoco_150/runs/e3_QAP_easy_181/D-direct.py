import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    flow = params["flow"]
    distance = params["distance"]
    n = 4
    model = pyo.ConcreteModel()
    model.W = pyo.RangeSet(0, n - 1)
    model.L = pyo.RangeSet(0, n - 1)
    model.x = pyo.Var(model.W, model.L, domain=pyo.Binary)
    model.z = pyo.Var(model.W, model.W, model.L, model.L, domain=pyo.NonNegativeReals)

    def assign_workstation(m, w):
        return sum(m.x[w, loc] for loc in m.L) == 1
    model.assign_workstation = pyo.Constraint(model.W, rule=assign_workstation)

    def assign_location(m, loc):
        return sum(m.x[w, loc] for w in m.W) == 1
    model.assign_location = pyo.Constraint(model.L, rule=assign_location)

    def z_le_x1(m, w1, w2, l1, l2):
        return m.z[w1, w2, l1, l2] <= m.x[w1, l1]
    model.z_le_x1 = pyo.Constraint(model.W, model.W, model.L, model.L, rule=z_le_x1)

    def z_le_x2(m, w1, w2, l1, l2):
        return m.z[w1, w2, l1, l2] <= m.x[w2, l2]
    model.z_le_x2 = pyo.Constraint(model.W, model.W, model.L, model.L, rule=z_le_x2)

    def z_ge_sum(m, w1, w2, l1, l2):
        return m.z[w1, w2, l1, l2] >= m.x[w1, l1] + m.x[w2, l2] - 1
    model.z_ge_sum = pyo.Constraint(model.W, model.W, model.L, model.L, rule=z_ge_sum)

    def total_cost(m):
        return sum(
            flow[w1][w2] * distance[l1][l2] * m.z[w1, w2, l1, l2]
            for w1 in m.W for w2 in m.W for l1 in m.L for l2 in m.L
        )
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
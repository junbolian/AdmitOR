import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    flow = params["flow_matrix"]
    dist = params["distance_matrix"]
    coords = params["room_coordinates"]
    n_units = params["num_units"]
    n_rooms = params["num_rooms"]

    model = pyo.ConcreteModel()
    model.U = pyo.RangeSet(0, n_units - 1)
    model.R = pyo.RangeSet(0, n_rooms - 1)
    model.UV = pyo.Set(initialize=[(u, v) for u in range(n_units) for v in range(n_units) if u != v])

    model.x = pyo.Var(model.U, model.R, domain=pyo.Binary)
    model.z = pyo.Var(model.UV, model.R, model.R, domain=pyo.NonNegativeReals, bounds=(0, 1))

    def one_unit(m, u):
        return sum(m.x[u, r] for r in m.R) == 1
    model.assign_unit = pyo.Constraint(model.U, rule=one_unit)

    def one_room(m, r):
        return sum(m.x[u, r] for u in m.U) == 1
    model.assign_room = pyo.Constraint(model.R, rule=one_room)

    def z_le_x1(m, u, v, r, s):
        return m.z[u, v, r, s] <= m.x[u, r]
    model.z_le_xu = pyo.Constraint(model.UV, model.R, model.R, rule=z_le_x1)

    def z_le_x2(m, u, v, r, s):
        return m.z[u, v, r, s] <= m.x[v, s]
    model.z_le_xv = pyo.Constraint(model.UV, model.R, model.R, rule=z_le_x2)

    def z_ge(m, u, v, r, s):
        return m.z[u, v, r, s] >= m.x[u, r] + m.x[v, s] - 1
    model.z_ge_sum = pyo.Constraint(model.UV, model.R, model.R, rule=z_ge)

    def total_cost(m):
        return sum(flow[u][v] * dist[r][s] * m.z[u, v, r, s]
                   for (u, v) in m.UV for r in m.R for s in m.R)
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    flow_in = params["flow_matrix"]
    dist_in = params["distance_matrix"]
    n_f = params["num_facilities"]
    n_l = params["num_locations"]

    def to_matrix(data, n):
        if isinstance(data[0], (list, tuple)):
            return data
        return [[data[i * n + j] for j in range(n)] for i in range(n)]

    flow = to_matrix(flow_in, n_f)
    dist = to_matrix(dist_in, n_l)

    model = pyo.ConcreteModel()
    model.facilities = pyo.RangeSet(0, n_f - 1)
    model.locations = pyo.RangeSet(0, n_l - 1)
    model.x = pyo.Var(model.facilities, model.locations, domain=pyo.Binary)

    def one_fac_rule(m, i):
        return sum(m.x[i, k] for k in m.locations) == 1
    model.one_facility = pyo.Constraint(model.facilities, rule=one_fac_rule)

    def one_loc_rule(m, k):
        return sum(m.x[i, k] for i in m.facilities) == 1
    model.one_location = pyo.Constraint(model.locations, rule=one_loc_rule)

    model.z = pyo.Var(
        model.facilities, model.facilities, model.locations, model.locations,
        domain=pyo.NonNegativeReals,
    )

    def lin_rule(m, i, j, p, q):
        if i < j:
            return m.z[i, j, p, q] >= m.x[i, p] + m.x[j, q] - 1
        return pyo.Constraint.Skip
    model.linearize = pyo.Constraint(
        model.facilities, model.facilities, model.locations, model.locations, rule=lin_rule
    )

    def objective_rule(m):
        return sum(
            flow[i][j] * dist[p][q] * m.z[i, j, p, q]
            for i in m.facilities
            for j in m.facilities
            if i < j
            for p in m.locations
            for q in m.locations
        )
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
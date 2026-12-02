import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_trucks = params["num_trucks"]
    n_req = params["num_required_segments"]
    cap = params["truck_capacity"]
    demands = [
        params["demand_segment_0_2"],
        params["demand_segment_0_6"],
        params["demand_segment_2_3"],
        params["demand_segment_2_4"],
    ]
    _cx = params["coord_x"]
    _cy = params["coord_y"]
    dist = params["distance_matrix"]

    task_uv = [(0, 2), (0, 6), (2, 3), (2, 4)]
    starts = []
    ends_n = []
    serv_cost = []
    task_of = []
    dem_of = []
    for i, (u, v) in enumerate(task_uv):
        for o in (0, 1):
            if o == 0:
                s, e = u, v
            else:
                s, e = v, u
            starts.append(s)
            ends_n.append(e)
            serv_cost.append(dist[s][e])
            task_of.append(i)
            dem_of.append(demands[i])

    P = range(len(starts))
    K = range(num_trucks)
    depot = 0
    M = 10

    model = pyo.ConcreteModel()
    model.y = pyo.Var(K, P, within=pyo.Binary)
    model.first = pyo.Var(K, P, within=pyo.Binary)
    model.last = pyo.Var(K, P, within=pyo.Binary)
    model.z = pyo.Var(K, P, P, within=pyo.Binary)
    model.pos = pyo.Var(K, P, within=pyo.NonNegativeReals)

    def cover_rule(m, i):
        return pyo.quicksum(m.y[k, p] for k in K for p in P if task_of[p] == i) == 1
    model.cover = pyo.Constraint(range(len(task_uv)), rule=cover_rule)

    def cap_rule(m, k):
        return pyo.quicksum(dem_of[p] * m.y[k, p] for p in P) <= cap
    model.capacity = pyo.Constraint(K, rule=cap_rule)

    def in_rule(m, k, p):
        return pyo.quicksum(m.z[k, q, p] for q in P if q != p) + m.first[k, p] == m.y[k, p]
    model.in_deg = pyo.Constraint(K, P, rule=in_rule)

    def out_rule(m, k, p):
        return pyo.quicksum(m.z[k, p, q] for q in P if q != p) + m.last[k, p] == m.y[k, p]
    model.out_deg = pyo.Constraint(K, P, rule=out_rule)

    def first_rule(m, k):
        return pyo.quicksum(m.first[k, p] for p in P) <= 1
    model.one_first = pyo.Constraint(K, rule=first_rule)

    def last_rule(m, k):
        return pyo.quicksum(m.last[k, p] for p in P) <= 1
    model.one_last = pyo.Constraint(K, rule=last_rule)

    def mtz_rule(m, k, p, q):
        if p == q:
            return pyo.Constraint.Skip
        return m.pos[k, q] >= m.pos[k, p] + 1 - M * (1 - m.z[k, p, q])
    model.mtz = pyo.Constraint(K, P, P, rule=mtz_rule)

    def obj_rule(m):
        service = pyo.quicksum(serv_cost[p] * m.y[k, p] for k in K for p in P)
        to_depot_start = pyo.quicksum(dist[depot][starts[p]] * m.first[k, p] for k in K for p in P)
        from_depot_end = pyo.quicksum(dist[ends_n[p]][depot] * m.last[k, p] for k in K for p in P)
        deadhead = pyo.quicksum(
            dist[ends_n[p]][starts[q]] * m.z[k, p, q]
            for k in K for p in P for q in P if p != q
        )
        return service + to_depot_start + from_depot_end + deadhead
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
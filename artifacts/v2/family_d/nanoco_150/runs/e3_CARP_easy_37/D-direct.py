import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    Q = params["vehicle_capacity"]
    dem = [
        params["service_demand_0_2"],
        params["service_demand_0_5"],
        params["service_demand_0_6"],
        params["service_demand_3_4"],
        params["service_demand_3_5"],
    ]
    dm = params["distance_matrix"]
    N = 7
    dist = [[float(dm[i * N + j]) for j in range(N)] for i in range(N)]

    T = range(5)
    Kset = range(2)
    Rset = range(2)
    edges = [(0, 2), (0, 5), (0, 6), (3, 4), (3, 5)]

    def start_node(t, r):
        u, v = edges[t]
        return u if r == 0 else v

    def end_node(t, r):
        u, v = edges[t]
        return v if r == 0 else u

    model = pyo.ConcreteModel()
    model.y = pyo.Var(T, Kset, domain=pyo.Binary)
    model.delta = pyo.Var(T, Rset, domain=pyo.Binary)
    model.s = pyo.Var(T, T, Kset, domain=pyo.Binary)
    model.u = pyo.Var(T, Kset, domain=pyo.NonNegativeReals)
    model.is_first = pyo.Var(T, Kset, domain=pyo.Binary)
    model.is_last = pyo.Var(T, Kset, domain=pyo.Binary)
    model.w = pyo.Var(T, T, Rset, Rset, Kset, domain=pyo.Binary)
    model.v = pyo.Var(T, Rset, Kset, domain=pyo.Binary)
    model.p = pyo.Var(T, Rset, Kset, domain=pyo.Binary)
    model.cons = pyo.ConstraintList()

    for t in T:
        model.cons.add(sum(model.y[t, k] for k in Kset) == 1)
    for k in Kset:
        model.cons.add(sum(dem[t] * model.y[t, k] for t in T) <= Q)
    for t in T:
        model.cons.add(sum(model.delta[t, r] for r in Rset) == 1)
    for t in T:
        for k in Kset:
            model.cons.add(model.s[t, t, k] == 0)
    for t in T:
        for r1 in Rset:
            for r2 in Rset:
                for k in Kset:
                    model.cons.add(model.w[t, t, r1, r2, k] == 0)
    for t in T:
        for k in Kset:
            model.cons.add(
                sum(model.s[t, t2, k] for t2 in T if t2 != t) <= model.y[t, k]
            )
            model.cons.add(
                sum(model.s[t1, t, k] for t1 in T if t1 != t) <= model.y[t, k]
            )
    for k in Kset:
        model.cons.add(
            sum(
                model.y[t, k] - sum(model.s[t1, t, k] for t1 in T if t1 != t)
                for t in T
            )
            <= 1
        )
    M = 5
    for t1 in T:
        for t2 in T:
            if t1 == t2:
                continue
            for k in Kset:
                model.cons.add(
                    model.u[t2, k]
                    >= model.u[t1, k] + 1 - M * (1 - model.s[t1, t2, k])
                )
    for t in T:
        for k in Kset:
            model.cons.add(model.u[t, k] <= M * model.y[t, k])
    for t in T:
        for k in Kset:
            in_sum = sum(model.s[t1, t, k] for t1 in T if t1 != t)
            model.cons.add(model.is_first[t, k] >= model.y[t, k] - in_sum)
            model.cons.add(model.is_first[t, k] <= model.y[t, k])
            model.cons.add(model.is_first[t, k] <= 1 - in_sum)
            out_sum = sum(model.s[t, t2, k] for t2 in T if t2 != t)
            model.cons.add(model.is_last[t, k] >= model.y[t, k] - out_sum)
            model.cons.add(model.is_last[t, k] <= model.y[t, k])
            model.cons.add(model.is_last[t, k] <= 1 - out_sum)
    for t in T:
        for r in Rset:
            for k in Kset:
                model.cons.add(model.v[t, r, k] <= model.is_first[t, k])
                model.cons.add(model.v[t, r, k] <= model.delta[t, r])
                model.cons.add(
                    model.v[t, r, k] >= model.is_first[t, k] + model.delta[t, r] - 1
                )
                model.cons.add(model.p[t, r, k] <= model.is_last[t, k])
                model.cons.add(model.p[t, r, k] <= model.delta[t, r])
                model.cons.add(
                    model.p[t, r, k] >= model.is_last[t, k] + model.delta[t, r] - 1
                )
    for t1 in T:
        for t2 in T:
            if t1 == t2:
                continue
            for r1 in Rset:
                for r2 in Rset:
                    for k in Kset:
                        model.cons.add(model.w[t1, t2, r1, r2, k] <= model.s[t1, t2, k])
                        model.cons.add(
                            model.w[t1, t2, r1, r2, k] <= model.delta[t1, r1]
                        )
                        model.cons.add(
                            model.w[t1, t2, r1, r2, k] <= model.delta[t2, r2]
                        )
                        model.cons.add(
                            model.w[t1, t2, r1, r2, k]
                            >= model.s[t1, t2, k]
                            + model.delta[t1, r1]
                            + model.delta[t2, r2]
                            - 2
                        )

    serv = sum(dist[edges[t][0]][edges[t][1]] for t in T)
    dh_first = sum(
        model.v[t, r, k] * dist[0][start_node(t, r)]
        for t in T
        for r in Rset
        for k in Kset
    )
    dh_last = sum(
        model.p[t, r, k] * dist[end_node(t, r)][0]
        for t in T
        for r in Rset
        for k in Kset
    )
    dh_mid = sum(
        model.w[t1, t2, r1, r2, k]
        * dist[end_node(t1, r1)][start_node(t2, r2)]
        for t1 in T
        for t2 in T
        if t1 != t2
        for r1 in Rset
        for r2 in Rset
        for k in Kset
    )
    model.obj = pyo.Objective(expr=serv + dh_first + dh_last + dh_mid, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
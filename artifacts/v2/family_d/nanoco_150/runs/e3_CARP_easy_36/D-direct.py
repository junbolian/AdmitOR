import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs
from itertools import combinations, permutations

def solve(params):
    dist = params["distance_matrix"]
    demands = params["service_demands"]
    Q = params["vehicle_capacity"]
    K = params["fleet_size"]
    req_edges = [(0, 5), (2, 5), (2, 6), (4, 6)]
    n_edges = 4

    subsets = []
    route_costs = []
    for r in range(1, n_edges + 1):
        for subset in combinations(range(n_edges), r):
            if sum(demands[i] for i in subset) > Q:
                continue
            m = len(subset)
            serv_len = sum(dist[req_edges[i][0]][req_edges[i][1]] for i in subset)
            min_dead = float("inf")
            for perm in permutations(subset):
                for mask in range(1 << m):
                    directed = []
                    for j, e in enumerate(perm):
                        u, v = req_edges[e]
                        if (mask & (1 << j)) == 0:
                            directed.append((u, v))
                        else:
                            directed.append((v, u))
                    dead = dist[0][directed[0][0]]
                    for j in range(m - 1):
                        dead += dist[directed[j][1]][directed[j + 1][0]]
                    dead += dist[directed[m - 1][1]][0]
                    if dead < min_dead:
                        min_dead = dead
            subsets.append(subset)
            route_costs.append(serv_len + min_dead)

    model = pyo.ConcreteModel()
    model.R = pyo.Set(initialize=range(len(subsets)))
    model.z = pyo.Var(model.R, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(route_costs[r] * model.z[r] for r in model.R),
        sense=pyo.minimize,
    )
    model.cover = pyo.ConstraintList()
    for e in range(n_edges):
        model.cover.add(
            sum(model.z[r] for r in model.R if e in subsets[r]) == 1
        )
    model.fleet = pyo.Constraint(
        expr=sum(model.z[r] for r in model.R) <= K
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
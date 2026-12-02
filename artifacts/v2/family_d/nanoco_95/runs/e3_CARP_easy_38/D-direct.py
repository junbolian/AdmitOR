import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance = params["distance_matrix"]
    demands = params["segment_demands"]
    capacity = params["vehicle_capacity"]
    segments = [(0, 3), (0, 4), (2, 3), (3, 4)]
    n_tasks = 4
    tasks = range(n_tasks)

    feasible = []
    costs = []
    for r in range(1, n_tasks + 1):
        for subset in itertools.combinations(tasks, r):
            if sum(demands[t] for t in subset) <= capacity:
                min_c = float("inf")
                for perm in itertools.permutations(subset):
                    for dirs in itertools.product([0, 1], repeat=r):
                        cost = 0.0
                        current = 0
                        for i, t in enumerate(perm):
                            u, v = segments[t]
                            if dirs[i] == 0:
                                start, endn = u, v
                            else:
                                start, endn = v, u
                            cost += distance[current][start]
                            cost += distance[start][endn]
                            current = endn
                        cost += distance[current][0]
                        if cost < min_c:
                            min_c = cost
                feasible.append(subset)
                costs.append(min_c)

    model = pyo.ConcreteModel()
    model.S = pyo.RangeSet(0, len(feasible) - 1)
    model.z = pyo.Var(model.S, domain=pyo.Binary)

    def cover_rule(m, t):
        return sum(m.z[s] for s in m.S if t in feasible[s]) == 1

    model.cover = pyo.Constraint(tasks, rule=cover_rule)
    model.num_veh = pyo.Constraint(expr=sum(model.z[s] for s in model.S) == 2)
    model.obj = pyo.Objective(
        expr=sum(costs[s] * model.z[s] for s in model.S), sense=pyo.minimize
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
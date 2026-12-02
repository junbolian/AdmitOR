import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2, 3, 4]
    positions = [0, 1, 2, 3, 4]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}

    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.visit = pyo.Var(cities, positions, domain=pyo.Binary)

    def one_position(m, c):
        return sum(m.visit[c, p] for p in positions) == 1
    model.one_position = pyo.Constraint(cities, rule=one_position)

    def one_city(m, p):
        return sum(m.visit[c, p] for c in cities) == 1
    model.one_city = pyo.Constraint(positions, rule=one_city)

    def depart_once(m, i):
        return sum(m.x[i, j] for j in cities if j != i) == 1
    model.depart_once = pyo.Constraint(cities, rule=depart_once)

    def arrive_once(m, j):
        return sum(m.x[i, j] for i in cities if i != j) == 1
    model.arrive_once = pyo.Constraint(cities, rule=arrive_once)

    model.successive = pyo.ConstraintList()
    for p in positions:
        nxt = (p + 1) % 5
        for i in cities:
            for j in cities:
                if i != j:
                    model.successive.add(
                        model.x[i, j] >= model.visit[i, p] + model.visit[j, nxt] - 1
                    )

    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
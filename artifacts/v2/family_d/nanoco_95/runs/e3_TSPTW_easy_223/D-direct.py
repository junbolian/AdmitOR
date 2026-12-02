import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4, 5, 6, 7]
    customers = [1, 2, 3, 4, 5, 6, 7]
    n_cust = 7

    dist = {}
    for i in nodes:
        for j in nodes:
            if i == j:
                dist[(i, j)] = 0.0
            else:
                a = min(i, j)
                b = max(i, j)
                dist[(i, j)] = params[f"dist_{a}_to_{b}"]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    tw_l = {i: params[f"tw{i}_lower"] for i in nodes}
    tw_u = {i: params[f"tw{i}_upper"] for i in nodes}
    serv = params["service_time"]
    max_shelf = params["max_shelf_life"]

    max_d = max(dist[a] for a in arcs)
    max_u = max(tw_u.values())
    min_l = min(tw_l.values())
    big_m = max_u - min_l + max_d + abs(serv) + 1.0

    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.t = pyo.Var(customers, domain=pyo.NonNegativeReals)
    model.u = pyo.Var(customers, bounds=(0, n_cust + 1))
    model.depart = pyo.Var(domain=pyo.NonNegativeReals)
    model.arrive_back = pyo.Var(domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(dist[(i, j)] * model.x[(i, j)] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    model.depot_out = pyo.Constraint(
        expr=sum(model.x[(0, j)] for j in customers) == 1
    )
    model.depot_in = pyo.Constraint(
        expr=sum(model.x[(i, 0)] for i in customers) == 1
    )
    for k in customers:
        model.add_component(
            f"enter_{k}",
            pyo.Constraint(
                expr=sum(model.x[(i, k)] for i in nodes if i != k) == 1
            ),
        )
        model.add_component(
            f"leave_{k}",
            pyo.Constraint(
                expr=sum(model.x[(k, j)] for j in nodes if j != k) == 1
            ),
        )

    for i in customers:
        model.add_component(
            f"twl_{i}", pyo.Constraint(expr=model.t[i] >= tw_l[i])
        )
        model.add_component(
            f"twu_{i}", pyo.Constraint(expr=model.t[i] <= tw_u[i])
        )
    model.dep_l = pyo.Constraint(expr=model.depart >= tw_l[0])
    model.dep_u = pyo.Constraint(expr=model.depart <= tw_u[0])
    model.arr_l = pyo.Constraint(expr=model.arrive_back >= tw_l[0])
    model.arr_u = pyo.Constraint(expr=model.arrive_back <= tw_u[0])
    model.duration = pyo.Constraint(
        expr=model.arrive_back - model.depart <= max_shelf
    )

    for j in customers:
        model.add_component(
            f"time_0_{j}",
            pyo.Constraint(
                expr=model.t[j]
                >= model.depart + dist[(0, j)] - big_m * (1 - model.x[(0, j)])
            ),
        )
    for i in customers:
        for j in customers:
            if i != j:
                model.add_component(
                    f"time_{i}_{j}",
                    pyo.Constraint(
                        expr=model.t[j]
                        >= model.t[i]
                        + serv
                        + dist[(i, j)]
                        - big_m * (1 - model.x[(i, j)])
                    ),
                )
        model.add_component(
            f"time_{i}_0",
            pyo.Constraint(
                expr=model.arrive_back
                >= model.t[i]
                + serv
                + dist[(i, 0)]
                - big_m * (1 - model.x[(i, 0)])
            ),
        )

    for i in customers:
        for j in customers:
            if i != j:
                model.add_component(
                    f"mtz_{i}_{j}",
                    pyo.Constraint(
                        expr=model.u[j]
                        >= model.u[i] + 1 - n_cust * (1 - model.x[(i, j)])
                    ),
                )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
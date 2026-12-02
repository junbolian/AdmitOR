import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n = int(params["num_cities"])
    cities = list(range(n))
    costs = {}
    for i in cities:
        for j in cities:
            if i != j:
                costs[(i, j)] = params[f"cost_{i}_{j}"]
    arcs = list(costs.keys())
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(costs[a] * model.x[a] for a in arcs), sense=pyo.minimize
    )

    def one_out(mod, i):
        return sum(mod.x[i, j] for j in cities if i != j) == 1

    def one_in(mod, j):
        return sum(mod.x[i, j] for i in cities if i != j) == 1

    model.one_out = pyo.Constraint(cities, rule=one_out)
    model.one_in = pyo.Constraint(cities, rule=one_in)

    model.pos = pyo.Var(cities, domain=pyo.Reals)
    model.pos[0].fix(params["city0_position"])
    lb = params["position_lower_bound"]
    ub = params["position_upper_bound"]
    for c in cities:
        if c != 0:
            model.pos[c].setlb(lb)
            model.pos[c].setub(ub)

    c0 = params["city0_position"]
    big_m = max(c0, ub) - lb + 1
    valid_pairs = [(i, j) for i in cities for j in cities if i != j and j != 0]

    def order_rule(mod, i, j):
        return mod.pos[j] >= mod.pos[i] + 1 - big_m * (1 - mod.x[i, j])

    model.order = pyo.Constraint(valid_pairs, rule=order_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
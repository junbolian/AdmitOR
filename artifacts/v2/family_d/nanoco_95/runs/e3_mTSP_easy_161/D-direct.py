import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n_nodes = int(params["num_nodes"])
    n_customers = int(params["num_customers"])
    n_vehicles = int(params["num_vehicles"])
    nodes = list(range(n_nodes))
    customers = list(range(1, n_nodes))
    depot = 0
    dist = {(i, j): params[f"distance_{i}_{j}"] for i in nodes for j in nodes}
    _coords = [(params[f"coord_{i}_x"], params[f"coord_{i}_y"]) for i in nodes]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(customers, bounds=(1, n_customers))

    def out_degree_customer(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_cust = pyo.Constraint(customers, rule=out_degree_customer)

    def in_degree_customer(mdl, j):
        return sum(mdl.x[i, j] for i in nodes if i != j) == 1
    model.in_cust = pyo.Constraint(customers, rule=in_degree_customer)

    def depot_out(mdl):
        return sum(mdl.x[depot, j] for j in nodes if j != depot) == n_vehicles
    model.depot_out = pyo.Constraint(rule=depot_out)

    def depot_in(mdl):
        return sum(mdl.x[i, depot] for i in nodes if i != depot) == n_vehicles
    model.depot_in = pyo.Constraint(rule=depot_in)

    def mtz(mdl, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mdl.u[i] - mdl.u[j] + n_customers * mdl.x[i, j] <= n_customers - 1
    model.mtz = pyo.Constraint(customers, customers, rule=mtz)

    def total_distance(mdl):
        return sum(dist[i, j] * mdl.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=total_distance, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
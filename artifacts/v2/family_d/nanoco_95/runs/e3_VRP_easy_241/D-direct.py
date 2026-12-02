import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist = params["distance_matrix"]
    hub_coordinates = params["hub_coordinates"]
    customer_coordinates = params["customer_coordinates"]
    num_vehicles = params["num_vehicles"]

    nodes = list(range(9))
    customers = list(range(1, 9))
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    mtz_pairs = [(i, j) for i in customers for j in customers if i != j]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, within=pyo.Binary)
    model.u = pyo.Var(customers, bounds=(1, 8))

    def obj_rule(mdl):
        return sum(dist[i][j] * mdl.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_degree(mdl, i):
        return sum(mdl.x[i, j] for j in nodes if j != i) == 1
    model.out_degree = pyo.Constraint(customers, rule=out_degree)

    def in_degree(mdl, i):
        return sum(mdl.x[j, i] for j in nodes if j != i) == 1
    model.in_degree = pyo.Constraint(customers, rule=in_degree)

    def depot_departures(mdl):
        return sum(mdl.x[0, j] for j in customers) <= num_vehicles
    model.depot_departures = pyo.Constraint(rule=depot_departures)

    def mtz(mdl, i, j):
        return mdl.u[i] - mdl.u[j] + 8 * mdl.x[i, j] <= 7
    model.mtz = pyo.Constraint(mtz_pairs, rule=mtz)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
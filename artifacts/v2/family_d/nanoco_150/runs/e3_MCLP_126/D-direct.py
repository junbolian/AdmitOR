import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["demand"]
    coverage_radius = params["coverage_radius"]
    num_stations = params["num_stations"]
    distance_matrix = params["distance_matrix"]

    n_clients = len(demand)
    n_facilities = len(distance_matrix[0])

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_clients - 1)
    model.J = pyo.RangeSet(0, n_facilities - 1)

    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    def cover_rule(mdl, i):
        eligible = [j for j in mdl.J if distance_matrix[i][j] <= coverage_radius]
        return mdl.x[i] <= sum(mdl.y[j] for j in eligible)

    model.cover_con = pyo.Constraint(model.I, rule=cover_rule)
    model.card_con = pyo.Constraint(expr=sum(model.y[j] for j in model.J) == num_stations)

    model.obj = pyo.Objective(
        expr=sum(demand[i] * model.x[i] for i in model.I),
        sense=pyo.maximize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
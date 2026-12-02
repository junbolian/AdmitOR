import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    installation_costs = params["installation_costs"]
    walking_distances = params["walking_distances"]
    num_stops = params["num_stops"]
    num_sites = params["num_sites"]

    model = pyo.ConcreteModel()
    model.stops = pyo.RangeSet(0, num_stops - 1)
    model.sites = pyo.RangeSet(0, num_sites - 1)

    model.open = pyo.Var(model.sites, domain=pyo.Binary)
    model.assign = pyo.Var(model.stops, model.sites, domain=pyo.Binary)

    def total_cost(m):
        fixed = sum(installation_costs[j] * m.open[j] for j in m.sites)
        travel = sum(walking_distances[i][j] * m.assign[i, j] for i in m.stops for j in m.sites)
        return fixed + travel
    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def one_site(m, i):
        return sum(m.assign[i, j] for j in m.sites) == 1
    model.cover = pyo.Constraint(model.stops, rule=one_site)

    def only_open(m, i, j):
        return m.assign[i, j] <= m.open[j]
    model.link = pyo.Constraint(model.stops, model.sites, rule=only_open)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'solve failed'}
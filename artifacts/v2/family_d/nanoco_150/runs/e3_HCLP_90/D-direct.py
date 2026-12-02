import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    installation_cost = params["installation_cost"]
    district_x = params["district_x"]
    district_y = params["district_y"]
    site_x = params["site_x"]
    site_y = params["site_y"]
    demand = params["demand"]
    distance = params["distance"]
    grant_revenue = params["grant_revenue"]
    coverage_radius = params["coverage_radius"]
    precision_radius = params["precision_radius"]

    n_sites = 10
    n_districts = 27

    model = pyo.ConcreteModel()
    model.sites = pyo.RangeSet(0, n_sites - 1)
    model.districts = pyo.RangeSet(0, n_districts - 1)

    model.y = pyo.Var(model.sites, domain=pyo.Binary)
    model.z = pyo.Var(model.districts, domain=pyo.Binary)

    def obj_rule(m):
        return (
            sum(installation_cost[j] * m.y[j] for j in m.sites)
            - sum(grant_revenue[i] * m.z[i] for i in m.districts)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def coverage_rule(m, i):
        expr = 0 * m.y[0]
        for j in m.sites:
            if distance[i][j] <= coverage_radius:
                expr += m.y[j]
        return expr >= 1

    model.coverage = pyo.Constraint(model.districts, rule=coverage_rule)

    def precision_rule(m, i):
        expr = 0 * m.y[0]
        for j in m.sites:
            if distance[i][j] <= precision_radius:
                expr += m.y[j]
        return m.z[i] <= expr

    model.precision = pyo.Constraint(model.districts, rule=precision_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
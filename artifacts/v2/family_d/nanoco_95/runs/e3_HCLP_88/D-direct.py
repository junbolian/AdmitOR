import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    installation_cost = params["installation_cost"]
    client_x = params["client_x"]
    client_y = params["client_y"]
    facility_x = params["facility_x"]
    facility_y = params["facility_y"]
    demand = params["demand"]
    distance_matrix = params["distance_matrix"]
    basic_radius_R1 = params["basic_radius_R1"]
    premium_radius_R2 = params["premium_radius_R2"]
    premium_bonus = params["premium_bonus"]

    n_clients = len(premium_bonus)
    n_facilities = len(installation_cost)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_clients - 1)
    model.J = pyo.RangeSet(0, n_facilities - 1)

    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.z = pyo.Var(model.I, domain=pyo.Binary)

    def obj_rule(m):
        install = sum(installation_cost[j] * m.y[j] for j in m.J)
        bonus = sum(premium_bonus[i] * m.z[i] for i in m.I)
        return install - bonus

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def basic_cover_rule(m, i):
        return sum(m.y[j] for j in m.J if distance_matrix[i][j] <= basic_radius_R1) >= 1

    model.basic_cover = pyo.Constraint(model.I, rule=basic_cover_rule)

    def premium_rule(m, i):
        return m.z[i] <= sum(m.y[j] for j in m.J if distance_matrix[i][j] <= premium_radius_R2)

    model.premium_link = pyo.Constraint(model.I, rule=premium_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
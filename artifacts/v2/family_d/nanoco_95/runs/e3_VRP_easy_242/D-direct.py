import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    dist_matrix = params["distance_matrix"]
    num_vehicles = params["num_vehicles"]
    num_clinics = params["num_clinics"]
    coordinates = params["coordinates"]

    model = pyo.ConcreteModel()
    model.V = pyo.RangeSet(0, num_clinics)
    model.C = pyo.RangeSet(1, num_clinics)

    model.x = pyo.Var(model.V, model.V, domain=pyo.Binary)
    for i in model.V:
        model.x[i, i].fix(0)

    model.u = pyo.Var(model.C, bounds=(1, num_clinics))

    def obj_rule(m):
        return sum(dist_matrix[i][j] * m.x[i, j] for i in m.V for j in m.V)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def enter_rule(m, j):
        return sum(m.x[i, j] for i in m.V) == 1
    model.enter_con = pyo.Constraint(model.C, rule=enter_rule)

    def leave_rule(m, i):
        return sum(m.x[i, j] for j in m.V) == 1
    model.leave_con = pyo.Constraint(model.C, rule=leave_rule)

    def depot_out_rule(m):
        return sum(m.x[0, j] for j in m.C) == num_vehicles
    model.depot_out_con = pyo.Constraint(rule=depot_out_rule)

    def depot_in_rule(m):
        return sum(m.x[i, 0] for i in m.C) == num_vehicles
    model.depot_in_con = pyo.Constraint(rule=depot_in_rule)

    def mtz_rule(m, i, j):
        if i != j:
            return m.u[i] - m.u[j] + num_clinics * m.x[i, j] <= num_clinics - 1
        return pyo.Constraint.Skip
    model.mtz_con = pyo.Constraint(model.C, model.C, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
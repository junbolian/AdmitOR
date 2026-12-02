import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    crew_capacities = params["crew_capacities"]
    fuel_costs = params["fuel_costs"]
    operating_costs = params["operating_costs"]
    num_crews = len(crew_capacities)
    num_zones = len(fuel_costs[0])
    model = pyo.ConcreteModel()
    model.crews = pyo.RangeSet(0, num_crews - 1)
    model.zones = pyo.RangeSet(0, num_zones - 1)
    model.x = pyo.Var(model.crews, model.zones, domain=pyo.Binary)
    def objective_rule(mod):
        return sum(operating_costs[i][j] * mod.x[i, j] for i in mod.crews for j in mod.zones)
    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)
    def assignment_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.crews) == 1
    model.assignment = pyo.Constraint(model.zones, rule=assignment_rule)
    def capacity_rule(mod, i):
        return sum(fuel_costs[i][j] * mod.x[i, j] for j in mod.zones) <= crew_capacities[i]
    model.capacity = pyo.Constraint(model.crews, rule=capacity_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
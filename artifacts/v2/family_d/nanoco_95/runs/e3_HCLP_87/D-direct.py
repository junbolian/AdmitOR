import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    construction_costs = params["construction_costs"]
    node_demands = params["node_demands"]
    bonus_values = params["bonus_values"]
    R1 = params["R1_safe_range"]
    R2 = params["R2_ultra_range"]
    distance_matrix = params["distance_matrix"]

    n_nodes = len(node_demands)
    n_sites = len(construction_costs)

    model = pyo.ConcreteModel()
    model.nodes = pyo.RangeSet(0, n_nodes - 1)
    model.sites = pyo.RangeSet(0, n_sites - 1)

    model.y = pyo.Var(model.sites, domain=pyo.Binary)
    model.z = pyo.Var(model.nodes, domain=pyo.Binary)

    def obj_rule(mod):
        investment = sum(construction_costs[j] * mod.y[j] for j in mod.sites)
        credits = sum(bonus_values[i] * mod.z[i] for i in mod.nodes)
        return investment - credits

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cover_rule(mod, i):
        return sum(mod.y[j] for j in mod.sites if distance_matrix[i][j] <= R1) >= 1

    model.cover = pyo.Constraint(model.nodes, rule=cover_rule)

    def ultra_rule(mod, i):
        return mod.z[i] <= sum(mod.y[j] for j in mod.sites if distance_matrix[i][j] <= R2)

    model.ultra = pyo.Constraint(model.nodes, rule=ultra_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
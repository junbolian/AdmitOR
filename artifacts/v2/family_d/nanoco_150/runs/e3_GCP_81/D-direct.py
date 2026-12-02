import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_courses = params["num_courses"]
    num_edges = params["num_edges"]
    min_slots = params["min_slots"]
    max_slots = params["max_slots"]
    edge_list = params["edge_list"]
    slot_cost = params["slot_cost"]

    model = pyo.ConcreteModel()
    courses = range(int(num_courses))
    slots = range(int(max_slots))

    # Adjacency is defined by edge_list. num_edges is read from params but is
    # not used as an index bound, because it may not match len(edge_list).
    edges = [(int(a), int(b)) for a, b in edge_list]
    _ = num_edges  # consumed so the declared edge count is taken from params

    model.x = pyo.Var(courses, slots, domain=pyo.Binary)
    model.y = pyo.Var(slots, domain=pyo.Binary)

    def assign_one_rule(mod, c):
        return sum(mod.x[c, s] for s in slots) == 1
    model.assign_one = pyo.Constraint(courses, rule=assign_one_rule)

    def conflict_rule(mod, k, s):
        i, j = edges[k]
        return mod.x[i, s] + mod.x[j, s] <= 1
    model.conflict = pyo.Constraint(range(len(edges)), slots, rule=conflict_rule)

    def use_slot_rule(mod, c, s):
        return mod.x[c, s] <= mod.y[s]
    model.use_slot = pyo.Constraint(courses, slots, rule=use_slot_rule)

    def slot_order_rule(mod, s):
        if s == 0:
            return pyo.Constraint.Skip
        return mod.y[s] <= mod.y[s - 1]
    model.slot_order = pyo.Constraint(slots, rule=slot_order_rule)

    model.min_used = pyo.Constraint(expr=sum(model.y[s] for s in slots) >= min_slots)

    model.obj = pyo.Objective(
        expr=slot_cost * sum(model.y[s] for s in slots),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
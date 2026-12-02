import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_tasks = params["num_tasks"]
    num_nodes = params["num_nodes"]
    num_conflict_pairs = params["num_conflict_pairs"]
    conflict_pairs = params["conflict_pairs"]
    allowable_nodes = params["allowable_nodes"]

    model = pyo.ConcreteModel()
    model.tasks = pyo.RangeSet(0, num_tasks - 1)
    model.nodes = pyo.RangeSet(0, num_nodes - 1)

    model.x = pyo.Var(model.tasks, model.nodes, domain=pyo.Binary)
    model.max_node = pyo.Var(domain=pyo.NonNegativeReals)

    def assign_rule(m, t):
        return sum(m.x[t, n] for n in allowable_nodes[t]) == 1
    model.assign = pyo.Constraint(model.tasks, rule=assign_rule)

    def not_allow_rule(m, t, n):
        if n not in allowable_nodes[t]:
            return m.x[t, n] == 0
        return pyo.Constraint.Skip
    model.not_allow = pyo.Constraint(model.tasks, model.nodes, rule=not_allow_rule)

    def conflict_rule(m, p, n):
        t1, t2 = conflict_pairs[p]
        return m.x[t1, n] + m.x[t2, n] <= 1
    model.conflicts = pyo.Constraint(range(num_conflict_pairs), model.nodes, rule=conflict_rule)

    def max_rule(m, t, n):
        return m.max_node >= n * m.x[t, n]
    model.max_constr = pyo.Constraint(model.tasks, model.nodes, rule=max_rule)

    model.obj = pyo.Objective(expr=model.max_node, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
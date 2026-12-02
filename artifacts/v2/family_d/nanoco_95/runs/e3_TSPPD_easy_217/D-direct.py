import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    distance_matrix = params["distance_matrix"]
    pickup_delivery_pairs = params["pickup_delivery_pairs"]
    num_nodes = params["num_nodes"]
    num_pairs = params["num_pairs"]
    model = pyo.ConcreteModel()
    model.N = pyo.RangeSet(0, num_nodes - 1)
    model.x = pyo.Var(model.N, model.N, within=pyo.Binary)
    model.u = pyo.Var(model.N, within=pyo.Reals)
    def obj_rule(mod):
        return sum(distance_matrix[i][j] * mod.x[i, j] for i in mod.N for j in mod.N)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)
    def out_degree_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.N if j != i) == 1
    model.out_degree = pyo.Constraint(model.N, rule=out_degree_rule)
    def in_degree_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.N if i != j) == 1
    model.in_degree = pyo.Constraint(model.N, rule=in_degree_rule)
    def no_loop_rule(mod, i):
        return mod.x[i, i] == 0
    model.no_loop = pyo.Constraint(model.N, rule=no_loop_rule)
    model.u[0].fix(0)
    for i in range(1, num_nodes):
        model.u[i].setlb(1)
        model.u[i].setub(num_nodes - 1)
    def mtz_rule(mod, i, j):
        if i == 0 or j == 0 or i == j:
            return pyo.Constraint.Skip
        return mod.u[i] - mod.u[j] + (num_nodes - 1) * mod.x[i, j] <= num_nodes - 2
    model.mtz = pyo.Constraint(model.N, model.N, rule=mtz_rule)
    model.precedence = pyo.ConstraintList()
    for pair in pickup_delivery_pairs:
        p, d = pair
        model.precedence.add(model.u[p] + 1 <= model.u[d])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
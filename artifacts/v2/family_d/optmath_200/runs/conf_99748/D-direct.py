import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4]
    pairs = [(i, j) for i in nodes for j in nodes if i != j]

    model.x = pyo.Var(nodes, domain=pyo.Binary)
    model.y = pyo.Var(pairs, bounds=(0, 1))

    model.exactly_two = pyo.Constraint(expr=sum(model.x[i] for i in nodes) == 2)

    model.con_y_le_xi = pyo.ConstraintList()
    model.con_y_le_xj = pyo.ConstraintList()
    model.con_y_ge_sum = pyo.ConstraintList()
    for i, j in pairs:
        model.con_y_le_xi.add(model.y[i, j] <= model.x[i])
        model.con_y_le_xj.add(model.y[i, j] <= model.x[j])
        model.con_y_ge_sum.add(model.y[i, j] >= model.x[i] + model.x[j] - 1)

    obj_expr = sum(
        params[f"interaction_score_{i}_{j}"] * model.y[i, j] for i, j in pairs
    )
    model.obj = pyo.Objective(expr=obj_expr, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'infeasible'}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    _ = params["edge_weights"]
    model = pyo.ConcreteModel()
    N = 12
    nodes = list(range(N))
    edge_list = [(3, 7), (1, 6), (0, 8), (1, 9), (2, 8), (4, 5), (5, 9), (4, 11), (9, 10), (0, 10), (2, 7), (1, 5), (1, 11), (4, 7), (3, 8), (5, 11), (8, 10), (0, 9), (0, 6), (2, 3), (6, 9)]
    E = len(edge_list)
    model.x = pyo.Var(range(E), domain=pyo.Binary)
    model.y = pyo.Var(nodes, domain=pyo.Binary)
    model.obj = pyo.Objective(expr=sum(model.y[i] for i in nodes), sense=pyo.maximize)
    inc = [[] for _ in nodes]
    for e, (u, v) in enumerate(edge_list):
        inc[u].append(e)
        inc[v].append(e)
    Mdeg = N - 1
    model.leaf_lb = pyo.ConstraintList()
    model.leaf_ub = pyo.ConstraintList()
    for i in nodes:
        deg = sum(model.x[e] for e in inc[i])
        model.leaf_lb.add(deg >= 2 - model.y[i])
        model.leaf_ub.add(deg <= 1 + (Mdeg - 1) * (1 - model.y[i]))
    model.tree_size = pyo.Constraint(expr=sum(model.x[e] for e in range(E)) == N - 1)
    dirs = ['fwd', 'bwd']
    model.f = pyo.Var(range(E), dirs, domain=pyo.NonNegativeReals)
    model.cap = pyo.ConstraintList()
    for e in range(E):
        model.cap.add(model.f[e, 'fwd'] <= (N - 1) * model.x[e])
        model.cap.add(model.f[e, 'bwd'] <= (N - 1) * model.x[e])
    model.bal = pyo.ConstraintList()
    root = 0
    for k in nodes:
        terms = []
        for e, (u, v) in enumerate(edge_list):
            if k == u:
                terms.append(model.f[e, 'fwd'])
                terms.append(-model.f[e, 'bwd'])
            elif k == v:
                terms.append(model.f[e, 'bwd'])
                terms.append(-model.f[e, 'fwd'])
        net = sum(terms)
        if k == root:
            model.bal.add(net == N - 1)
        else:
            model.bal.add(net == -1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}
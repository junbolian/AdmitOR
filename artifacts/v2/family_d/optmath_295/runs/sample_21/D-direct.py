import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def _sort_key(x):
    try:
        return (0, float(x))
    except Exception:
        return (1, str(x))


def _as_matrix(distance):
    if hasattr(distance, "tolist"):
        distance = distance.tolist()

    if isinstance(distance, dict):
        keys = list(distance.keys())
        if keys and isinstance(keys[0], tuple):
            nodes = sorted({p for key in keys for p in key[:2]}, key=_sort_key)
            idx = {node: t for t, node in enumerate(nodes)}
            n = len(nodes)
            D = [[0.0] * n for _ in range(n)]
            for key, val in distance.items():
                D[idx[key[0]]][idx[key[1]]] = float(val)
            return D
        row_keys = sorted(distance.keys(), key=_sort_key)
        n = len(row_keys)
        D = [[0.0] * n for _ in range(n)]
        for i, rk in enumerate(row_keys):
            row = distance[rk]
            if isinstance(row, dict):
                for j, ck in enumerate(row_keys):
                    if ck in row:
                        D[i][j] = float(row[ck])
                    elif str(ck) in row:
                        D[i][j] = float(row[str(ck)])
                    else:
                        try:
                            D[i][j] = float(row[int(ck)])
                        except Exception:
                            D[i][j] = 0.0
            else:
                row_l = list(row)
                for j in range(min(n, len(row_l))):
                    D[i][j] = float(row_l[j])
        return D

    seq = list(distance)
    if not seq:
        return []
    if isinstance(seq[0], dict):
        return _as_matrix({i: seq[i] for i in range(len(seq))})
    if isinstance(seq[0], (list, tuple)):
        return [[float(v) for v in row] for row in seq]

    vals = [float(v) for v in seq]
    L = len(vals)
    n_sq = int(round(L ** 0.5))
    if n_sq > 0 and n_sq * n_sq == L:
        return [vals[i * n_sq:(i + 1) * n_sq] for i in range(n_sq)]

    disc = 1 + 4 * L
    root = int(round(disc ** 0.5))
    if root * root == disc:
        n = (1 + root) // 2
        if n > 0 and n * (n - 1) == L:
            D = [[0.0] * n for _ in range(n)]
            t = 0
            for i in range(n):
                for j in range(n):
                    if i != j:
                        D[i][j] = vals[t]
                        t += 1
            return D
    raise ValueError("cannot interpret distance")


def solve(params):
    D = _as_matrix(params["distance"])
    k = params["num_facilities_open"]
    n = len(D)
    nodes = list(range(n))
    pairs = [(i, j) for i in nodes for j in nodes if i != j]

    model = pyo.ConcreteModel()
    model.open_fac = pyo.Var(nodes, domain=pyo.Binary)
    model.pair_sel = pyo.Var(pairs, domain=pyo.Binary)

    model.total_dispersion = pyo.Objective(
        expr=sum(D[i][j] * model.pair_sel[i, j] for (i, j) in pairs),
        sense=pyo.maximize,
    )

    model.exact_count = pyo.Constraint(
        expr=sum(model.open_fac[i] for i in nodes) == k
    )

    def ub_from(mdl, i, j):
        return mdl.pair_sel[i, j] <= mdl.open_fac[i]

    def ub_to(mdl, i, j):
        return mdl.pair_sel[i, j] <= mdl.open_fac[j]

    def lb_both(mdl, i, j):
        return mdl.pair_sel[i, j] >= mdl.open_fac[i] + mdl.open_fac[j] - 1

    model.ub_i = pyo.Constraint(pairs, rule=ub_from)
    model.ub_j = pyo.Constraint(pairs, rule=ub_to)
    model.lb_ij = pyo.Constraint(pairs, rule=lb_both)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_dispersion))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}
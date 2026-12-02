import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def _is_number(v):
    if isinstance(v, bool) or isinstance(v, (str, bytes, list, tuple, dict)):
        return False
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


def _as_list(seq):
    if isinstance(seq, dict):
        def sort_key(k):
            try:
                return (0, int(k))
            except (TypeError, ValueError):
                return (1, str(k))
        return [seq[k] for k in sorted(seq.keys(), key=sort_key)]
    return list(seq)


def _build_cost(cc, n_p, n_c):
    """Map (producer, contract) -> unit cost.

    Accepts nested rows cost[producer][contract], a flat row-major vector,
    or dicts keyed by (i, j) / producer / flat index.
    """
    cost = {}
    if isinstance(cc, dict):
        k0 = next(iter(cc))
        v0 = cc[k0]
        if isinstance(k0, tuple):
            for (a, b), v in cc.items():
                cost[int(a), int(b)] = float(v)
        elif isinstance(v0, dict):
            for a, row in cc.items():
                for b, v in row.items():
                    cost[int(a), int(b)] = float(v)
        elif isinstance(v0, (list, tuple)):
            for a, row in cc.items():
                for b, v in enumerate(row):
                    cost[int(a), b] = float(v)
        elif _is_number(v0):
            span = n_p * n_c
            if len(cc) >= span or (span - 1) in cc or str(span - 1) in cc:
                for i in range(n_p):
                    for j in range(n_c):
                        idx = i * n_c + j
                        if idx in cc:
                            cost[i, j] = float(cc[idx])
                        else:
                            cost[i, j] = float(cc[str(idx)])
            else:
                for i in range(n_p):
                    val = cc[i] if i in cc else cc[str(i)]
                    for j in range(n_c):
                        cost[i, j] = float(val)
        else:
            raise ValueError("unrecognized cost_coefficient")
    else:
        seq = list(cc)
        v0 = seq[0]
        if isinstance(v0, dict):
            for i, row in enumerate(seq):
                for b, v in row.items():
                    cost[i, int(b)] = float(v)
        elif isinstance(v0, (list, tuple)):
            for i, row in enumerate(seq):
                for j, v in enumerate(row):
                    cost[i, j] = float(v)
        elif _is_number(v0):
            if len(seq) >= n_p * n_c:
                for i in range(n_p):
                    for j in range(n_c):
                        cost[i, j] = float(seq[i * n_c + j])
            elif len(seq) == n_p:
                for i in range(n_p):
                    for j in range(n_c):
                        cost[i, j] = float(seq[i])
            elif len(seq) == n_c:
                for i in range(n_p):
                    for j in range(n_c):
                        cost[i, j] = float(seq[j])
            else:
                for i in range(n_p):
                    for j in range(n_c):
                        cost[i, j] = float(seq[i * n_c + j])
        else:
            for i, row in enumerate(seq):
                for j in range(n_c):
                    cost[i, j] = float(row[j])
    return cost


def solve(params):
    producer_capacity = [float(v) for v in _as_list(params["producer_capacity"])]
    contract_demand = [float(v) for v in _as_list(params["contract_demand"])]
    min_contributors = [float(v) for v in _as_list(params["min_contributors"])]
    producer_min_delivery = [float(v) for v in _as_list(params["producer_min_delivery"])]
    n_producers = len(producer_capacity)
    n_contracts = len(contract_demand)
    cost = _build_cost(params["cost_coefficient"], n_producers, n_contracts)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    def objective_rule(mdl):
        return sum(cost[i, j] * mdl.x[i, j] for i in mdl.I for j in mdl.J)

    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def capacity_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= producer_capacity[i]

    model.capacity_constraint = pyo.Constraint(model.I, rule=capacity_rule)

    def demand_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) >= contract_demand[j]

    model.demand_constraint = pyo.Constraint(model.J, rule=demand_rule)

    def contributors_rule(mdl, j):
        return sum(mdl.y[i, j] for i in mdl.I) >= min_contributors[j]

    model.contributors_constraint = pyo.Constraint(model.J, rule=contributors_rule)

    def min_delivery_rule(mdl, i, j):
        return mdl.x[i, j] >= producer_min_delivery[i] * mdl.y[i, j]

    model.min_delivery_constraint = pyo.Constraint(model.I, model.J, rule=min_delivery_rule)

    def link_rule(mdl, i, j):
        return mdl.x[i, j] <= producer_capacity[i] * mdl.y[i, j]

    model.link_constraint = pyo.Constraint(model.I, model.J, rule=link_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except (ValueError, TypeError):
        return {"objective": None, "status": "failed"}
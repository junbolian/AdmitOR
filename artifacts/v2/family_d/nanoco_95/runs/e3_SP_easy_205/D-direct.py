import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    arc_costs = params["arc_costs"]
    arc_capacities = params["arc_capacities"]
    source_supply = params["source_supply"]
    sink_supply = params["sink_supply"]
    intermediate_node_supply = params["intermediate_node_supply"]

    arcs = [
        (0, 1), (0, 2), (0, 6), (0, 8),
        (1, 2), (1, 5),
        (2, 3), (2, 6),
        (3, 4), (3, 7),
        (4, 5),
        (5, 6), (5, 7),
        (6, 7), (6, 8),
        (7, 8),
    ]
    n_arcs = len(arcs)
    nodes = range(9)

    def _seq_len(val):
        if isinstance(val, (str, bytes, dict)):
            return None
        try:
            return len(val)
        except TypeError:
            return None

    def _arc_value(seq, i):
        ln = _seq_len(seq)
        if ln is None:
            return float(seq)
        return float(seq[i])

    def _supply_of(n):
        if n == 0:
            val = source_supply
            ln = _seq_len(val)
            if isinstance(val, dict):
                return float(val[n])
            if ln is None:
                return float(val)
            if ln >= 9:
                return float(val[n])
            return float(val[0])
        if n == 8:
            val = sink_supply
            ln = _seq_len(val)
            if isinstance(val, dict):
                return float(val[n])
            if ln is None:
                return float(val)
            if ln >= 9:
                return float(val[n])
            return float(val[0])
        ins = intermediate_node_supply
        if isinstance(ins, dict):
            return float(ins[n])
        ln = _seq_len(ins)
        if ln is None:
            return float(ins)
        if ln == 7:
            return float(ins[n - 1])
        if ln >= 9:
            return float(ins[n])
        if ln == 1:
            return float(ins[0])
        return float(ins[n - 1])

    model = pyo.ConcreteModel()
    model.arc_flow = pyo.Var(range(n_arcs), domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i):
        return mdl.arc_flow[i] <= _arc_value(arc_capacities, i)

    model.cap_limit = pyo.Constraint(range(n_arcs), rule=cap_rule)

    def obj_rule(mdl):
        return pyo.quicksum(
            _arc_value(arc_costs, i) * mdl.arc_flow[i] for i in range(n_arcs)
        )

    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def balance_rule(mdl, n):
        terms = []
        for i, (u, v) in enumerate(arcs):
            if u == n:
                terms.append(mdl.arc_flow[i])
            elif v == n:
                terms.append(-mdl.arc_flow[i])
        rhs = _supply_of(n)
        if not terms:
            if abs(rhs) <= 1e-9:
                return pyo.Constraint.Feasible
            return pyo.Constraint.Infeasible
        expr = pyo.quicksum(terms) - rhs
        if expr.is_constant():
            if abs(pyo.value(expr)) <= 1e-9:
                return pyo.Constraint.Feasible
            return pyo.Constraint.Infeasible
        return pyo.quicksum(terms) == rhs

    model.flow_balance = pyo.Constraint(nodes, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    early_penalty = params["early_penalty"]
    late_penalty = params["late_penalty"]
    earliest_landing = params["earliest_landing"]
    latest_landing = params["latest_landing"]
    target_landing = params["target_landing"]

    if "separation_i_before_j" in params:
        separation = params["separation_i_before_j"]
    else:
        separation = None
        for key in params:
            normalized = "".join(ch for ch in str(key).lower() if ch.isalnum())
            if "separation" in normalized:
                separation = params[key]
                break
        if separation is None:
            known = {
                "early_penalty",
                "late_penalty",
                "earliest_landing",
                "latest_landing",
                "target_landing",
            }
            extras = [key for key in params.keys() if key not in known]
            if len(extras) == 1:
                separation = params[extras[0]]
            else:
                separation = params["separation_i_before_j"]

    def get_sep(i, j):
        rows = []
        if isinstance(separation, dict):
            for row_key in (i, str(i)):
                if row_key in separation:
                    rows.append(separation[row_key])
            for tuple_key in ((i, j), (str(i), str(j)), (i, str(j)), (str(i), j)):
                if tuple_key in separation:
                    return float(separation[tuple_key])
            for text_key in (f"{i},{j}", f"{i}_{j}", f"{i}-{j}", f"({i}, {j})", f"({i},{j})"):
                if text_key in separation:
                    return float(separation[text_key])
        else:
            rows.append(separation[i])
        for row in rows:
            if isinstance(row, dict):
                for col_key in (j, str(j)):
                    if col_key in row:
                        return float(row[col_key])
            else:
                return float(row[j])
        raise KeyError((i, j))

    if isinstance(earliest_landing, dict):
        aircraft = sorted(earliest_landing.keys(), key=lambda x: (str(type(x)), str(x)))
    else:
        aircraft = list(range(len(earliest_landing)))

    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=aircraft)

    def time_bounds(mod, i):
        return (float(earliest_landing[i]), float(latest_landing[i]))

    model.land_time = pyo.Var(model.I, bounds=time_bounds)
    model.earliness = pyo.Var(model.I, domain=pyo.NonNegativeReals)
    model.lateness = pyo.Var(model.I, domain=pyo.NonNegativeReals)

    pair_list = [(i, j) for i in aircraft for j in aircraft if i < j]
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.precedes = pyo.Var(model.pairs, domain=pyo.Binary)

    span = 0.0
    for i in aircraft:
        for j in aircraft:
            if i == j:
                continue
            cand = float(latest_landing[i]) - float(earliest_landing[j]) + get_sep(i, j)
            if cand > span:
                span = cand
    big_m = span + 1.0

    def early_rule(mod, i):
        return mod.earliness[i] >= float(target_landing[i]) - mod.land_time[i]

    model.early_constr = pyo.Constraint(model.I, rule=early_rule)

    def late_rule(mod, i):
        return mod.lateness[i] >= mod.land_time[i] - float(target_landing[i])

    model.late_constr = pyo.Constraint(model.I, rule=late_rule)

    def sep_before_rule(mod, i, j):
        return mod.land_time[j] >= mod.land_time[i] + get_sep(i, j) - big_m * (1 - mod.precedes[i, j])

    model.sep_ij = pyo.Constraint(model.pairs, rule=sep_before_rule)

    def sep_after_rule(mod, i, j):
        return mod.land_time[i] >= mod.land_time[j] + get_sep(j, i) - big_m * mod.precedes[i, j]

    model.sep_ji = pyo.Constraint(model.pairs, rule=sep_after_rule)

    def objective_rule(mod):
        return sum(
            float(early_penalty[i]) * mod.earliness[i] + float(late_penalty[i]) * mod.lateness[i]
            for i in mod.I
        )

    model.total_penalty = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_penalty))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
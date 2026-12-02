import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    proc = params["processing_time"]
    n_batches = 4
    n_units = 3
    batches = range(n_batches)
    units = range(n_units)
    positions = range(n_batches)

    model = pyo.ConcreteModel()

    model.x = pyo.Var(positions, batches, within=pyo.Binary)

    def assign_batch_rule(mdl, b):
        return sum(mdl.x[pos, b] for pos in positions) == 1
    model.assign_batch = pyo.Constraint(batches, rule=assign_batch_rule)

    def assign_position_rule(mdl, pos):
        return sum(mdl.x[pos, b] for b in batches) == 1
    model.assign_position = pyo.Constraint(positions, rule=assign_position_rule)

    def proc_time_rule(mdl, pos, u):
        return sum(mdl.x[pos, b] * proc[b][u] for b in batches)
    model.proc_time = pyo.Expression(positions, units, rule=proc_time_rule)

    model.completion = pyo.Var(positions, units, within=pyo.NonNegativeReals)

    def base_rule(mdl):
        return mdl.completion[0, 0] >= mdl.proc_time[0, 0]
    model.base_cons = pyo.Constraint(rule=base_rule)

    def seq_on_machine_rule(mdl, pos, u):
        if pos == 0:
            return pyo.Constraint.Skip
        return mdl.completion[pos, u] >= mdl.completion[pos - 1, u] + mdl.proc_time[pos, u]
    model.seq_on_machine = pyo.Constraint(positions, units, rule=seq_on_machine_rule)

    def seq_of_batch_rule(mdl, pos, u):
        if u == 0:
            return pyo.Constraint.Skip
        return mdl.completion[pos, u] >= mdl.completion[pos, u - 1] + mdl.proc_time[pos, u]
    model.seq_of_batch = pyo.Constraint(positions, units, rule=seq_of_batch_rule)

    model.makespan = pyo.Objective(expr=model.completion[n_batches - 1, n_units - 1], sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.makespan))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}
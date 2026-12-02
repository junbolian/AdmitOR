def solve(params):
    import pyomo.environ as pyo
    from pyomo.contrib.appsi.solvers.highs import Highs

    dist = params["distance_matrix"]
    num_nodes = params["num_nodes"]
    num_customers = params["num_customers"]
    num_vehicles = params["num_vehicles"]

    model = pyo.ConcreteModel()

    nodes = range(num_nodes)
    customers = range(1, num_nodes)
    vehicles = range(num_vehicles)

    model.x = pyo.Var(nodes, nodes, vehicles, domain=pyo.Binary)
    model.u = pyo.Var(customers, vehicles, bounds=(1, num_customers))

    def zero_diag(mod, i, v):
        return mod.x[i, i, v] == 0
    model.zero_diag = pyo.Constraint(nodes, vehicles, rule=zero_diag)

    def objective_rule(mod):
        return sum(dist[i][j] * mod.x[i, j, v]
                   for i in nodes for j in nodes for v in vehicles)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def visit_once(mod, j):
        return sum(mod.x[i, j, v] for i in nodes if i != j for v in vehicles) == 1
    model.visit_once = pyo.Constraint(customers, rule=visit_once)

    def flow_balance(mod, h, v):
        return (sum(mod.x[i, h, v] for i in nodes if i != h) ==
                sum(mod.x[h, j, v] for j in nodes if j != h))
    model.flow_balance = pyo.Constraint(nodes, vehicles, rule=flow_balance)

    def depart_once(mod, v):
        return sum(mod.x[0, j, v] for j in customers) == 1
    model.depart_once = pyo.Constraint(vehicles, rule=depart_once)

    def mtz_subtour(mod, i, j, v):
        if i == j:
            return pyo.Constraint.Skip
        return (mod.u[i, v] - mod.u[j, v] +
                num_customers * mod.x[i, j, v] <= num_customers - 1)
    model.mtz_subtour = pyo.Constraint(customers, customers, vehicles, rule=mtz_subtour)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}
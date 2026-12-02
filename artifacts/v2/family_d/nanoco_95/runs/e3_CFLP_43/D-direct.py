import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    installation_cost = params["installation_cost"]
    volume_capacity = params["volume_capacity"]
    customer_demand = params["customer_demand"]
    delivery_cost_matrix = params["delivery_cost_matrix"]
    locker_coordinates_x = params["locker_coordinates_x"]
    locker_coordinates_y = params["locker_coordinates_y"]
    customer_coordinates_x = params["customer_coordinates_x"]
    customer_coordinates_y = params["customer_coordinates_y"]

    n_cust = len(customer_demand)
    n_lock = len(installation_cost)

    model = pyo.ConcreteModel()
    model.customers = pyo.RangeSet(0, n_cust - 1)
    model.lockers = pyo.RangeSet(0, n_lock - 1)

    model.open_locker = pyo.Var(model.lockers, domain=pyo.Binary)
    model.serve = pyo.Var(model.customers, model.lockers, domain=pyo.Binary)

    model.total_cost = pyo.Objective(
        expr=(
            sum(installation_cost[j] * model.open_locker[j] for j in model.lockers)
            + sum(
                delivery_cost_matrix[i][j] * model.serve[i, j]
                for i in model.customers
                for j in model.lockers
            )
        ),
        sense=pyo.minimize,
    )

    def single_source_rule(mod, i):
        return sum(mod.serve[i, j] for j in mod.lockers) == 1

    model.single_source = pyo.Constraint(model.customers, rule=single_source_rule)

    def capacity_rule(mod, j):
        return (
            sum(customer_demand[i] * mod.serve[i, j] for i in mod.customers)
            <= volume_capacity[j] * mod.open_locker[j]
        )

    model.capacity_limit = pyo.Constraint(model.lockers, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}
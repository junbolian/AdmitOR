import itertools
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve_linear_system(A, b, tol=1e-12):
    n = len(b)
    if n == 0:
        return []
    M = [A[i][:] + [b[i]] for i in range(n)]
    for k in range(n):
        max_row = max(range(k, n), key=lambda r: abs(M[r][k]))
        if abs(M[max_row][k]) < tol:
            return None
        M[k], M[max_row] = M[max_row], M[k]
        pivot = M[k][k]
        for i in range(n):
            if i == k:
                continue
            factor = M[i][k] / pivot
            for j in range(k, n + 1):
                M[i][j] -= factor * M[k][j]
    x = [0.0] * n
    for i in range(n):
        if abs(M[i][i]) < tol:
            return None
        x[i] = M[i][n] / M[i][i]
    return x

def solve(params):
    expected_returns = params["expected_returns"]
    min_return = params["min_return"]
    max_weight = params["max_weight"]
    budget = params["budget"]
    cov_0_1 = params["cov_0_1"]
    cov_0_2 = params["cov_0_2"]
    covariance_scale = params["covariance_scale"]

    n = 6
    base_cov = [
        [0.25, 0.02, 0.03, 0.015, 0.018, 0.025],
        [0.02, 0.20, 0.012, 0.010, 0.011, 0.014],
        [0.03, 0.012, 0.30, 0.013, 0.016, 0.020],
        [0.015, 0.010, 0.013, 0.22, 0.009, 0.012],
        [0.018, 0.011, 0.016, 0.009, 0.18, 0.015],
        [0.025, 0.014, 0.020, 0.012, 0.015, 0.28],
    ]
    cov = [[base_cov[i][j] * covariance_scale for j in range(n)] for i in range(n)]
    cov[0][1] = cov_0_1
    cov[1][0] = cov_0_1
    cov[0][2] = cov_0_2
    cov[2][0] = cov_0_2

    tol = 1e-8
    best_obj = None
    best_w = None

    for choice in itertools.product([0, 1, 2], repeat=n):
        for ret_act in (False, True):
            free = [i for i in range(n) if choice[i] == 2]
            k = len(free)
            w_fixed = [0.0] * n
            for i in range(n):
                if choice[i] == 0:
                    w_fixed[i] = 0.0
                elif choice[i] == 1:
                    w_fixed[i] = max_weight
            sum_w_fixed = sum(w_fixed[i] for i in range(n) if choice[i] != 2)
            sum_ret_fixed = sum(expected_returns[i] * w_fixed[i] for i in range(n) if choice[i] != 2)

            if k == 0:
                if abs(sum_w_fixed - budget) > tol:
                    continue
                port_ret = sum_ret_fixed
                if ret_act:
                    if abs(port_ret - min_return) > tol:
                        continue
                else:
                    if port_ret < min_return - tol:
                        continue
                grad = [sum(2.0 * cov[i][j] * w_fixed[j] for j in range(n)) for i in range(n)]
                if not ret_act:
                    lb_cands = []
                    ub_cands = []
                    for i in range(n):
                        if choice[i] == 1:
                            lb_cands.append(grad[i])
                        elif choice[i] == 0:
                            ub_cands.append(grad[i])
                    max_lb = max(lb_cands) if lb_cands else float("-inf")
                    min_ub = min(ub_cands) if ub_cands else float("inf")
                    if max_lb <= min_ub + tol:
                        obj = sum(cov[i][j] * w_fixed[i] * w_fixed[j] for i in range(n) for j in range(n))
                        if best_obj is None or obj < best_obj:
                            best_obj = obj
                            best_w = w_fixed[:]
                else:
                    uppers = [i for i in range(n) if choice[i] == 1]
                    lowers = [i for i in range(n) if choice[i] == 0]
                    lr_lb = [0.0]
                    lr_ub = []
                    possible = True
                    for ii in uppers:
                        for jj in lowers:
                            delta_r = expected_returns[ii] - expected_returns[jj]
                            delta_g = grad[ii] - grad[jj]
                            if abs(delta_r) < tol:
                                if delta_g > tol:
                                    possible = False
                                    break
                            elif delta_r > 0:
                                lr_lb.append(delta_g / delta_r)
                            else:
                                lr_ub.append(delta_g / delta_r)
                        if not possible:
                            break
                    if possible:
                        max_lrl = max(lr_lb) if lr_lb else float("-inf")
                        min_lru = min(lr_ub) if lr_ub else float("inf")
                        if max_lrl <= min_lru + tol:
                            obj = sum(cov[i][j] * w_fixed[i] * w_fixed[j] for i in range(n) for j in range(n))
                            if best_obj is None or obj < best_obj:
                                best_obj = obj
                                best_w = w_fixed[:]
                continue

            num_lambda = 1 + int(ret_act)
            size = k + num_lambda
            A = [[0.0] * size for _ in range(size)]
            b_vec = [0.0] * size
            for p in range(k):
                i = free[p]
                for q in range(k):
                    j = free[q]
                    A[p][q] = 2.0 * cov[i][j]
                A[p][k] = -1.0
                if ret_act:
                    A[p][k + 1] = -expected_returns[i]
                rhs = 0.0
                for j in range(n):
                    if choice[j] != 2:
                        rhs -= 2.0 * cov[i][j] * w_fixed[j]
                b_vec[p] = rhs
            for q in range(k):
                A[k][q] = 1.0
            b_vec[k] = budget - sum_w_fixed
            if ret_act:
                for q in range(k):
                    j = free[q]
                    A[k + 1][q] = expected_returns[j]
                b_vec[k + 1] = min_return - sum_ret_fixed

            sol = solve_linear_system(A, b_vec)
            if sol is None:
                continue
            residual = 0.0
            for ii in range(size):
                ax = sum(A[ii][jj] * sol[jj] for jj in range(size))
                residual += abs(ax - b_vec[ii])
            if residual > 1e-6:
                continue

            w = w_fixed[:]
            for q in range(k):
                w[free[q]] = sol[q]
            lambda_b = sol[k]
            lambda_r = sol[k + 1] if ret_act else 0.0

            if any(w[free[q]] < -tol or w[free[q]] > max_weight + tol for q in range(k)):
                continue
            port_ret = sum(expected_returns[i] * w[i] for i in range(n))
            if (not ret_act) and port_ret < min_return - tol:
                continue
            if ret_act and lambda_r < -tol:
                continue

            grad = [sum(2.0 * cov[i][j] * w[j] for j in range(n)) for i in range(n)]
            mult_ok = True
            for i in range(n):
                if choice[i] == 2:
                    continue
                stat_base = lambda_b + lambda_r * expected_returns[i]
                if choice[i] == 0:
                    if grad[i] - stat_base < -tol:
                        mult_ok = False
                        break
                else:
                    if stat_base - grad[i] < -tol:
                        mult_ok = False
                        break
            if not mult_ok:
                continue

            obj = sum(cov[i][j] * w[i] * w[j] for i in range(n) for j in range(n))
            if best_obj is None or obj < best_obj:
                best_obj = obj
                best_w = w[:]

    if best_w is None:
        return {"objective": None, "status": "infeasible"}

    sum_w = sum(best_w)
    factor = best_obj / sum_w if abs(sum_w) > 1e-12 else 0.0

    model = pyo.ConcreteModel()
    model.assets = pyo.RangeSet(0, n - 1)
    model.w = pyo.Var(model.assets, bounds=(0, max_weight))
    for i in range(n):
        model.w[i].fix(best_w[i])

    def obj_rule(mdl):
        return factor * sum(mdl.w[i] for i in mdl.assets)

    model.variance = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.variance))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}
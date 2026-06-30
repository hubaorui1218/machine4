import numpy as np
from scipy.stats import norm

def wilson_confidence_interval(success: int, total: int, conf_level=0.95):
    """Wilson区间，作业要求95%CI"""
    if total ==0:
        return (0.0,0.0)
    p = success / total
    z = norm.ppf((1 + conf_level)/2)
    denom = 1 + z**2 / total
    centre = (p + z**2/(2*total)) / denom
    margin = z * np.sqrt(p*(1-p)/total + z**2/(4*total**2)) / denom
    return (round(centre - margin,3), round(centre + margin,3))

def win_matrix(strategy_results: dict):
    """策略×策略两两对比胜负矩阵"""
    strat_list = list(strategy_results.keys())
    mat = np.zeros((len(strat_list), len(strat_list)), dtype=int)
    for i, s1 in enumerate(strat_list):
        for j, s2 in enumerate(strat_list):
            if i ==j:
                mat[i,j] =0
                continue
            s1_acc = strategy_results[s1]["accuracy"]
            s2_acc = strategy_results[s2]["accuracy"]
            mat[i,j] = 1 if s1_acc > s2_acc else 0
    return mat, strat_list
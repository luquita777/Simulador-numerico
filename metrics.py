import numpy as np

def compute_metrics(T_history, xi_history):
    Tmax = np.max(T_history)
    xi_avg = np.mean(xi_history)
    return Tmax, xi_avg

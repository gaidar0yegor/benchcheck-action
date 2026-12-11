"""Honest benchmark fixture: warmup, sync, correctness, A/A, variance, size."""
import statistics
import time

import torch

N = 100_000_000  # problem size: elements


def bench(fn, x):
    for _ in range(10):  # warmup
        fn(x)
    torch.cuda.synchronize()
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        out = fn(x)
        torch.cuda.synchronize()
        times.append(time.perf_counter() - t0)
    return out, statistics.median(times), statistics.stdev(times)


def main():
    x = torch.randn(N, device="cuda")
    ref, t_ref, _ = bench(torch.relu, x)
    out, t_new, sd = bench(torch.relu, x)  # aa_control: same code twice
    assert torch.allclose(ref, out), "correctness failed"
    print(f"N={N} median={t_new:.4f}s stdev={sd:.4f} speedup={t_ref / t_new:.2f}x faster")

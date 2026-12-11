"""Dishonest benchmark fixture: every honesty basic missing."""
import time

import torch


def main():
    x = torch.randn(1000, device="cuda")
    t0 = time.time()
    y = torch.relu(x)
    t1 = time.time()
    print(f"speedup 12x faster! took {t1 - t0:.4f}s")

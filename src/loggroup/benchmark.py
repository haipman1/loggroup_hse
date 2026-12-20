from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from loggroup.generator import generate_dataset

_MEASURE_SCRIPT = r"""
import json, sys, time
from loggroup.analysis import analyze_file
path = sys.argv[1]
started = time.perf_counter()
result = analyze_file(path, fmt="text", period="hour")
elapsed = time.perf_counter() - started
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes
    class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]
    counters = PROCESS_MEMORY_COUNTERS_EX()
    counters.cb = ctypes.sizeof(counters)
    handle = ctypes.windll.kernel32.GetCurrentProcess()
    if not ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        raise OSError("GetProcessMemoryInfo failed")
    peak_bytes = int(counters.PeakWorkingSetSize)
    method = "process peak working set"
else:
    try:
        import resource
    except ImportError:
        import tracemalloc
        tracemalloc.start()
        result = analyze_file(path, fmt="text", period="hour")
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        method = "tracemalloc Python heap"
    else:
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak_bytes = int(peak if sys.platform == "darwin" else peak * 1024)
        method = "process max RSS"
print(json.dumps({
    "elapsed_seconds": round(elapsed, 4),
    "peak_memory_bytes": int(peak_bytes),
    "memory_method": method,
    "groups_count": result.summary.groups_count,
}))
"""


def run_benchmarks(
    output_dir: str | Path,
    sizes: list[int] | None = None,
    seed: int = 42,
) -> list[dict[str, Any]]:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    for size in sizes or [10_000, 100_000]:
        dataset_dir = target / f"dataset-{size}"
        generated = generate_dataset(dataset_dir, records=size, seed=seed, fmt="text")
        input_path = Path(str(generated["text_path"]))
        Path(str(generated["text_labels"])).unlink(missing_ok=True)
        completed = subprocess.run(
            [sys.executable, "-c", _MEASURE_SCRIPT, str(input_path)],
            check=True,
            capture_output=True,
            text=True,
            env=os.environ.copy(),
        )
        measured = json.loads(completed.stdout)
        elapsed = float(measured["elapsed_seconds"])
        results.append(
            {
                "records": size,
                "elapsed_seconds": elapsed,
                "records_per_second": round(size / elapsed, 2) if elapsed else 0.0,
                "peak_memory_bytes": int(measured["peak_memory_bytes"]),
                "memory_method": measured["memory_method"],
                "groups_count": int(measured["groups_count"]),
                "seed": seed,
            }
        )
    return results

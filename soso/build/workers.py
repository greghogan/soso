from pathlib import Path
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread


def build_jobs(event_count, Path=Path):
    """Bound event workers, not individual TeX passes or image operations."""
    requested = os.environ.get("SOSO_BUILD_JOBS", "3")
    if not requested.isdecimal() or int(requested) < 1:
        raise ValueError("SOSO_BUILD_JOBS must be a positive integer")
    cpus = (
        len(os.sched_getaffinity(0))
        if hasattr(os, "sched_getaffinity")
        else (os.cpu_count() or 1)
    )
    # Respect Linux container CPU quotas as well as affinity.
    quota = Path("/sys/fs/cgroup/cpu.max")
    if quota.is_file():
        limit, period = quota.read_text().split()
        if limit != "max":
            cpus = min(cpus, max(1, int(limit) // int(period)))
    # Reserve roughly 1 GiB per event, including its staged assets and TeX work.
    memory_workers = cpus
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        total = int(re.search(r"MemTotal:\s+(\d+)", meminfo.read_text())[1]) * 1024
        memory_limit = Path("/sys/fs/cgroup/memory.max")
        if memory_limit.is_file() and memory_limit.read_text().strip() != "max":
            total = min(total, int(memory_limit.read_text()))
        memory_workers = max(1, total // (1024**3))
    return min(int(requested), cpus, memory_workers, max(1, event_count))


def build_events(entries, build_event, jobs):
    # Each event is serial internally. Wait for running tasks on failure so their
    # diagnostics are complete; callers must not export/promote a failed build.
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(build_event, entries))


def progress(message):
    print(message, flush=True)


def command_heartbeat(done, name, log, started):
    while not done.wait(30):
        elapsed = time.monotonic() - started
        with log.open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, size - 16384))
            tail = stream.read().decode(errors="replace").splitlines()
        phase = next(
            (
                line.removeprefix("[build progress] ")
                for line in reversed(tail)
                if line.startswith("[build progress] ")
            ),
            "",
        )
        progress(
            f"Still running {name} ({elapsed:.0f}s, {size:,} log bytes)."
            + (f" {phase}" if phase else "")
        )


def commands(stage, report, logs, env):
    def run(name, command, cwd=stage, command_env=None, *, label=None):
        record = {"name": name, "argv": command}
        report["commands"].append(record)
        command_started = time.monotonic()
        log = logs / (name + ".log")
        label = label or name
        progress(f"Starting {label}.")
        try:
            with log.open("w") as stream:
                done = Event()
                heartbeat = Thread(
                    target=command_heartbeat, args=(done, label, log, command_started)
                )
                heartbeat.start()
                try:
                    subprocess.run(
                        command,
                        cwd=cwd,
                        env=command_env or env,
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                        check=True,
                    )
                finally:
                    done.set()
                    heartbeat.join()
        except subprocess.CalledProcessError as error:
            record["exit_code"] = error.returncode
            tail = "\n".join(log.read_text(errors="replace").splitlines()[-14:])
            progress(
                f"Failed {label} after {time.monotonic() - command_started:.1f}s. See build-logs/{log.name}."
            )
            raise RuntimeError(
                f"{label} failed (exit {error.returncode}). See build-logs/{log.name}\n{tail}"
            ) from error
        else:
            record["exit_code"] = 0
            progress(f"Finished {label} in {time.monotonic() - command_started:.1f}s.")
        finally:
            record["seconds"] = round(time.monotonic() - command_started, 3)

    return run

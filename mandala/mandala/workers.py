"""Several processes at once, for the work that is done frame by frame.

What is done to a frame takes time and does not depend on any other frame, so
the frames of an animation can be shared out between processes, one for every
core of the computer (up to ``USUAL_LIMIT``, unless a number is asked for).
The result is the same, byte for byte, as with one.

The processes are started afresh ("spawn") on every system. They load the
script that started them, so a script must do its work under
``if __name__ == "__main__":`` - as Python asks of every script that starts
processes on Windows.
"""
from __future__ import annotations

import multiprocessing
import os
import pickle
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from typing import Callable, Iterator, Optional, Tuple

# A process takes a moment to start (it loads numpy and Pillow anew), so it has
# to have at least this many frames to do.
FRAMES_PER_PROCESS = 2

# Windows cannot wait for more processes than this at once.
WINDOWS_LIMIT = 61

# Unless a number is asked for, no more processes than this are used. The work
# moves whole pictures through memory, and past some number of processes it is
# the memory that sets the pace, not the cores. Measured on a computer with 64
# cores (128 threads), the mangonel's walk of 960 frames: 132 s with 1 process,
# 10.9 s with 16, 9.2 s with 32, 9.6 s with 64, 11.2 s with 128.
USUAL_LIMIT = 32

# Settings by which numpy's libraries decide how many threads to use for their
# own sums. With a process for every core, more than one each would only get
# in each other's way.
_THREAD_SETTINGS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")


def available_cores() -> int:
    """How many cores this process may use."""
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:                      # Windows, macOS: no such limit to ask for
        return os.cpu_count() or 1


def usual() -> int:
    """How many processes are used when no number is asked for: one a core, up to ``USUAL_LIMIT``."""
    return min(available_cores(), USUAL_LIMIT)


def worker_count(frames: int, workers: Optional[int] = None) -> int:
    """How many processes to share ``frames`` frames between; 1 means this one alone.

    ``workers`` is the most that may be used: None for the usual number (see
    :func:`usual`), 1 for no other processes.
    """
    if workers is None:
        workers = usual()
    if workers < 1:
        raise ValueError(f"the number of processes must be at least 1, not {workers}")
    if sys.platform == "win32":
        workers = min(workers, WINDOWS_LIMIT)
    return max(1, min(workers, frames // FRAMES_PER_PROCESS))


def can_be_sent(thing: object) -> bool:
    """Can this be handed to another process? (A lambda, for one, cannot.)"""
    try:
        pickle.dumps(thing)
    except Exception:
        return False
    return True


def _start_from(path: str) -> None:
    """In a process of a pool: do what the file says to start with (see :func:`pool`)."""
    with open(path, "rb") as handle:
        start, arguments = pickle.load(handle)
    start(*arguments)


@contextmanager
def pool(count: int, start: Callable[..., None], arguments: Tuple) -> Iterator[ProcessPoolExecutor]:
    """``count`` processes, each of which calls ``start(*arguments)`` once before it gets work.

    What they start with is put into a file that each of them reads. Handed
    over directly it holds every start up: a process is sent its data through
    a pipe that takes 64 KB, reads what is beyond that only once it has loaded
    its modules, and until then the next process is not started. (With the
    960 frames of an animation in the data, a new process every 55 ms: after
    3.5 seconds, when the work was done, 62 of 128 had got going.)
    """
    with tempfile.NamedTemporaryFile(prefix="mandala-", suffix=".job", delete=False) as handle:
        pickle.dump((start, arguments), handle, pickle.HIGHEST_PROTOCOL)
    before = {name: os.environ.get(name) for name in _THREAD_SETTINGS}
    os.environ.update(dict.fromkeys(_THREAD_SETTINGS, "1"))    # read by a process as it starts
    try:
        with ProcessPoolExecutor(count, mp_context=multiprocessing.get_context("spawn"),
                                 initializer=_start_from, initargs=(handle.name,)) as processes:
            yield processes
    finally:
        for name, value in before.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        os.unlink(handle.name)

"""A tiny Monte-Carlo ARQ simulator + a plot of utilisation vs window size."""
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from telecom_tools import utilisation


def simulate_utilisation(protocol: str, a: float, window: int, p: float, n_frames: int = 20000, seed: int = 0) -> float:
    """Send n_frames, each fails with prob p, and count time in units of T_frame."""
    rng = random.Random(seed)
    rtt = 1 + 2 * a  # one frame time + round trip, in frame times
    total_time = 0.0
    sent_ok = 0
    while sent_ok < n_frames:
        if protocol == "stop_and_wait":
            total_time += rtt                     # every attempt costs a full round trip
            if rng.random() > p:
                sent_ok += 1
        else:
            # Pipelined: send a burst of `window` frames, then wait if the window is too small.
            burst = window
            cycle = max(burst, rtt)
            errors = [rng.random() < p for _ in range(burst)]
            if protocol == "selective_repeat":
                sent_ok += errors.count(False)    # only bad frames are resent later
            else:  # go_back_n: everything after the first error is resent
                sent_ok += errors.index(True) if True in errors else burst
            total_time += cycle
    return n_frames / total_time


def plot_utilisation(a: float, p: float, max_window: int, path: str = "utilisation.png") -> str:
    windows = list(range(1, max_window + 1, max(1, max_window // 60)))
    plt.figure(figsize=(7, 4))
    for proto in ("go_back_n", "selective_repeat"):
        plt.plot(windows, [utilisation(proto, a, w, p) for w in windows], label=proto.replace("_", " ").title())
    plt.axhline(utilisation("stop_and_wait", a, 1, p), color="grey", ls="--", label="Stop And Wait")
    plt.xlabel("Window size W (frames)")
    plt.ylabel("Utilisation U")
    plt.title(f"ARQ utilisation (a = {a:.1f}, frame error prob = {p:.3f})")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()
    return path


###Simulation doesn't match the formula in telecom_tools.py exactly for go-back-n, but it's close enough for a sanity check. This is because in real go-back-n, the window slides continously and the no. of frames wasted for 
###each error is K = W and in the simulation frames are sent as bursts, so K = W - k where k is the lost frame's position.
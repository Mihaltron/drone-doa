"""Measure the error at different noise levels and save results.png."""
import matplotlib.pyplot as plt
import numpy as np

from doa import estimate_direction
from simulate import record

SNRS = [-15, -10, -5, 0, 5, 10, 20]
TRIALS = 200


def angle_error(a, b):
    return abs((a - b + 180) % 360 - 180)


def main():
    rng = np.random.default_rng(0)
    med_az, p90_az, med_el = [], [], []
    print("| SNR, dB | azimuth median | azimuth 90% | elevation median |")
    print("|---|---|---|---|")
    for snr in SNRS:
        az_err, el_err = [], []
        for _ in range(TRIALS):
            az, el = rng.uniform(0, 360), rng.uniform(10, 70)
            az_hat, el_hat = estimate_direction(record(az, el, snr, rng))
            az_err.append(angle_error(az_hat, az))
            el_err.append(abs(el_hat - el))
        med_az.append(np.median(az_err))
        p90_az.append(np.percentile(az_err, 90))
        med_el.append(np.median(el_err))
        print(f"| {snr} | {med_az[-1]:.1f}° | {p90_az[-1]:.1f}° | {med_el[-1]:.1f}° |")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(SNRS, med_az, "o-", label="azimuth, median")
    ax.plot(SNRS, p90_az, "o--", label="azimuth, 90% of cases")
    ax.plot(SNRS, med_el, "s-", label="elevation, median")
    ax.set(xlabel="SNR, dB", ylabel="error, degrees", yscale="log",
           title="Direction error in simulation (0.1 s of sound)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("results.png", dpi=150)


if __name__ == "__main__":
    main()

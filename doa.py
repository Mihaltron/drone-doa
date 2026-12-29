"""Find the direction to a sound source with a small microphone array."""
from itertools import combinations

import numpy as np

C = 343.0      # speed of sound, m/s
FS = 48_000    # sample rate, Hz
BAND = (300.0, 6000.0)  # frequencies used by GCC-PHAT, Hz

# Four microphones in a square, 20 cm side, flat on the ground (metres).
MICS = np.array([[-0.1, -0.1, 0], [0.1, -0.1, 0], [0.1, 0.1, 0], [-0.1, 0.1, 0]])


def unit_vector(az_deg, el_deg):
    """Azimuth and elevation in degrees -> unit vector to the source."""
    az, el = np.radians([az_deg, el_deg])
    return np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])


def gcc_phat(a, b, max_delay, fs=FS, upsample=8):
    """Return how many seconds signal `a` arrives later than signal `b`."""
    n = len(a) + len(b)
    cross = np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n))
    cross /= np.abs(cross) + 1e-12            # keep the phase, drop the loudness
    freq = np.fft.rfftfreq(n, 1 / fs)
    cross[(freq < BAND[0]) | (freq > BAND[1])] = 0
    corr = np.fft.irfft(cross, n * upsample)  # zero padding = finer time steps

    limit = int(np.ceil(max_delay * fs * upsample))
    corr = np.concatenate([corr[-limit:], corr[:limit + 1]])
    return (np.argmax(corr) - limit) / (fs * upsample)


def estimate_direction(signals, mics=MICS, fs=FS):
    """signals: (n_mics, n_samples). Returns (azimuth, elevation) in degrees."""
    rows, delays = [], []
    for i, j in combinations(range(len(mics)), 2):
        base = mics[i] - mics[j]
        max_delay = np.linalg.norm(base) / C
        rows.append(base[:2])
        delays.append(gcc_phat(signals[i], signals[j], max_delay, fs))

    # Far source: (p_i - p_j) . u = -c * delay_ij. Solve for u_x and u_y.
    ux, uy = np.linalg.lstsq(np.array(rows), -C * np.array(delays), rcond=None)[0]
    horizontal = min(np.hypot(ux, uy), 1.0)
    # A flat array cannot tell up from down. We assume the source is above it.
    return np.degrees(np.arctan2(uy, ux)) % 360, np.degrees(np.arccos(horizontal))

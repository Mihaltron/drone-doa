"""Make fake microphone recordings of a drone."""
import numpy as np

from doa import C, FS, MICS, unit_vector


def drone_sound(n, rng, fs=FS, blade_hz=190.0):
    """Four motors with slightly different speeds, plus wind noise from the props."""
    t = np.arange(n) / fs
    sound = np.zeros(n)
    for _ in range(4):
        f0 = blade_hz * rng.uniform(0.95, 1.05)
        for k in range(1, 25):
            sound += np.sin(2 * np.pi * k * f0 * t + rng.uniform(0, 2 * np.pi)) / k
    air = rng.standard_normal(n)
    return sound / sound.std() + 0.5 * air


def record(az_deg, el_deg, snr_db, rng, n=4800, mics=MICS, fs=FS):
    """What each microphone hears: a delayed copy of the drone plus its own noise."""
    source = drone_sound(n, rng, fs)
    spectrum = np.fft.rfft(source)
    freq = np.fft.rfftfreq(n, 1 / fs)
    delays = -(mics @ unit_vector(az_deg, el_deg)) / C
    clean = np.fft.irfft(spectrum * np.exp(-2j * np.pi * freq * delays[:, None]), n)
    noise = rng.standard_normal(clean.shape) * source.std() * 10 ** (-snr_db / 20)
    return clean + noise

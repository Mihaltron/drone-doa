# drone-doa

Finds the direction to a drone by its sound, using four microphones.

This is a first step toward my bachelor's thesis idea: detecting and tracking
small drones with microphones and a camera. For now it works only on simulated sound.

![Error at different noise levels](results.png)

## How it works

1. Sound reaches each microphone at a slightly different time.
2. For every pair of microphones, GCC-PHAT finds that time difference.
3. Least squares turns the six differences into one direction (azimuth and elevation).

The array is a 20 cm square. Each estimate uses 0.1 s of sound.

## Results

200 random directions per row, elevation from 10° to 70°.

| SNR, dB | azimuth median | azimuth 90% | elevation median |
|---|---|---|---|
| -15 | 30.1° | 113.3° | 18.4° |
| -10 | 7.9° | 41.0° | 8.3° |
| -5 | 1.1° | 2.8° | 1.1° |
| 0 | 0.4° | 1.0° | 0.4° |
| 5 | 0.2° | 0.4° | 0.2° |
| 10 | 0.1° | 0.2° | 0.1° |
| 20 | 0.1° | 0.1° | 0.1° |

Below about -5 dB the method starts to pick wrong peaks and the error grows fast.

## Run

```
pip install -r requirements.txt
python -m pytest
python evaluate.py
```

## Limits

- The drone sound is synthetic, not a real recording.
- Noise is independent in each microphone. Real wind, echoes and traffic are harder.
- One source only, and it must be far away.
- A flat array cannot tell up from down, so the source is assumed to be above it.
- It gives a direction, not a distance.

## Next

- Test on real drone recordings from open datasets.
- Smooth the direction over time with a Kalman filter.
- Build the array with real microphones on a Raspberry Pi.

## Note

I made this first version with an AI assistant (Claude).

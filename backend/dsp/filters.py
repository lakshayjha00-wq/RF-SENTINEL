
from statistics import median
import math


def moving_average(values, window=5):
    if window < 1:
        raise ValueError("Window must be positive")

    result = []

    for i in range(len(values)):
        start = max(0, i - window + 1)
        samples = values[start:i + 1]
        result.append(sum(samples) / len(samples))

    return result


def rolling_median(times, values, seconds=2.0):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Invalid filter window")

    if len(times) != len(values):
        raise ValueError("Mismatched input lengths")

    result = []
    left = 0

    for i, timestamp in enumerate(times):

        while times[left] < timestamp - seconds:
            left += 1

        result.append(median(values[left:i + 1]))

    return result


import statistics as st


def extract_features(times, values):

    if len(values) < 2 or len(times) != len(values):
        raise ValueError("Invalid signal recording")

    gaps = [
        b - a for a, b in zip(times, times[1:])
    ]

    if any(gap <= 0 for gap in gaps):
        raise ValueError("Invalid timestamps")

    changes = [
        b - a for a, b in zip(values, values[1:])
    ]

    center = st.median(values)

    return {
        "sample_count": len(values),

        "duration_s": times[-1] - times[0],

        "mean_dbm": st.mean(values),

        "median_dbm": center,

        "minimum_dbm": min(values),

        "maximum_dbm": max(values),

        "range_db": max(values) - min(values),

        "variance_db2": st.pvariance(values),

        "stddev_db": st.pstdev(values),

        "median_absolute_deviation_db": st.median(
            abs(value - center) for value in values
        ),

        "distinct_values": len(set(values)),

        "largest_change_db": max(
            abs(change) for change in changes
        ),

        "observed_poll_hz": (
            len(gaps) / (times[-1] - times[0])
        ),

        "maximum_sampling_gap_s": max(gaps),

        "repeated_sample_fraction": (
            sum(change == 0 for change in changes)
            / len(changes)
        ),

        "independent_rf_sample_hz": None
    }

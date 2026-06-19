import time


def rate_limit_check(timestamps, max_calls, window_seconds, now=None):
    """Sliding-window rate-limit gate. Pure function.

    Args:
        timestamps: ascending-sorted list of monotonic-clock timestamps of
            past calls. Treated as immutable.
        max_calls: positive int; the maximum number of calls allowed within
            the window.
        window_seconds: positive float; the width of the sliding window.
        now: current monotonic time. Defaults to ``time.monotonic()`` when
            ``None``.

    Returns:
        A 2-tuple ``(allowed, updated_timestamps)``:
            - ``allowed`` is ``True`` if a new call fits within the window
              (count after pruning is strictly less than ``max_calls``).
            - ``updated_timestamps`` is the input list with stale entries
              removed and, if allowed, the current timestamp appended. The
              input list is never mutated.

    Raises:
        ValueError: if ``max_calls`` is less than 1.
        ValueError: if ``window_seconds`` is at or below 0.
    """
    if max_calls < 1:
        raise ValueError(f"max_calls must be >= 1, got {max_calls}")
    if window_seconds <= 0:
        raise ValueError(f"window_seconds must be > 0, got {window_seconds}")

    if now is None:
        now = time.monotonic()

    cutoff = now - window_seconds
    pruned = [t for t in timestamps if t > cutoff]

    if len(pruned) < max_calls:
        return True, pruned + [now]
    return False, pruned
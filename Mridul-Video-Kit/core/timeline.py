"""Half-open source intervals, in seconds. Removed points map to None."""
from math import isfinite


def mapping(duration, cuts=()):
    if not isfinite(duration) or duration <= 0:
        raise ValueError("Invalid source duration")
    result = []
    cursor = out = 0.0
    for start, end in sorted(cuts):
        if not cursor <= start < end <= duration:
            raise ValueError("Invalid or overlapping cuts")
        if start > cursor:
            result.append(dict(sourceIn=cursor, sourceOut=start, outputIn=out))
            out += start - cursor
        cursor = end
    if cursor < duration:
        result.append(dict(sourceIn=cursor, sourceOut=duration, outputIn=out))
    if not result:
        raise ValueError("No footage remains")
    return result


def output_time(spans, t):
    for span in spans:
        if span["sourceIn"] <= t < span["sourceOut"]:
            return span["outputIn"] + (t - span["sourceIn"])
    return None


def remap_interval(spans, start, end):
    """Split captions or beats crossing a cut, preserving only retained parts."""
    if not 0 <= start < end:
        raise ValueError("Invalid range")
    for span in spans:
        a, b = max(span["sourceIn"], start), min(span["sourceOut"], end)
        if a < b:
            offset = span["outputIn"] - span["sourceIn"]
            yield a + offset, b + offset

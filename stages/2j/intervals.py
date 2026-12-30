"""Byte arithmetic only. Endpoints are exclusive. Never construct a device tree or boot arguments."""
MIB = 1 << 20
GIB = 1 << 30
LIMIT = 1 << 64


def need(condition, message):
    if not condition:
        raise ValueError(message)


def integer(n):
    need(type(n) is int and 0 <= n < LIMIT, "unsigned byte value")
    return n


def span(start, length):
    integer(start)
    need(integer(length) > 0, "empty range")
    need(length <= LIMIT - start, "wraparound")
    return start, start + length


def ranges(items):
    """Raw (start, length) pairs. Reject overlapping claims before any merging."""
    need(isinstance(items, (list, tuple)), "missing range list")
    result = []
    for pair in items:
        need(isinstance(pair, (tuple, list)) and len(pair) == 2, "range shape")
        result.append(span(*pair))
    result.sort()
    need(all(end <= start for (_, end), (start, _) in zip(result, result[1:])), "overlap")
    return result


def union(intervals):
    """Coalesce already checked half-open intervals of one class, including touching edges."""
    out = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def total(parts):
    return sum(b - a for a, b in parts)


def intersect(parts, window):
    lo, hi = window
    return [(max(a, lo), min(b, hi)) for a, b in parts if a < hi and lo < b]


def geometry(items):
    banks = ranges(items)
    need(banks, "no banks")
    amount = total(banks)
    width = banks[-1][1] - banks[0][0]
    gaps = [c - b for (_, b), (c, _) in zip(banks, banks[1:]) if c > b]
    # Counterexample: treating the sum as a single length at the first base.
    overlap = total(intersect(banks, (banks[0][0], banks[0][0] + amount)))
    return dict(raw_ranges=len(banks), continuous=not gaps, total_bytes=amount,
                span_bytes=width, gap_bytes=gaps, false_inclusion_bytes=amount - overlap,
                omitted_bytes=amount - overlap)


def coverage_ceiling(items, inside=16 * GIB, below=4 * GIB):
    """Optimistic bound, not an allocator. Outside coverage must lie below the window."""
    banks = ranges(items)
    need(banks and integer(inside) and integer(below), "bound")
    amount = total(banks)
    bound = min(amount, inside + below)
    low = 0
    for (base, end), (start, _) in zip(banks, banks[1:]):
        low += end - base
        if start - end >= inside:
            # Either no upper bytes, or lower bytes can only come from the outside aperture.
            bound = min(bound, max(low, amount - low + min(low, below)))
    return bound


def page_runs(parts, page):
    """Round the union of one class inward. Input uses exclusive ends."""
    need(type(page) is int and page in (4096, 16384), "page bytes")
    result = []
    for a, b in union(parts):
        start, end = (a + page - 1) // page * page, b // page * page
        if start < end:
            result.append((start, end))
    return result


def synthetic(*, source, banks, owners, fixed, requests, mmio, unknown, window,
              page, slots, used, excluded):
    """Necessary checks for a completely synthetic window. No physical placement is inferred."""
    need(source == "synthetic", "source")
    need(unknown == [], "unresolved placeholder")
    need(type(page) is int and page in (4096, 16384), "page bytes")
    need(type(slots) is int and 1 <= slots <= 4096, "slot budget")
    lo, hi = ranges([window])[0]
    length = hi - lo
    need(hi < LIMIT and lo % page == 0 and 256 * MIB <= length <= 16 * GIB
         and length % (2 * MIB) == 0, "window shape")
    need(0 < integer(used) < length, "head")
    head = used + max(length // 64, 32 * MIB)
    head = (head + 16383) // 16384 * 16384
    need(head <= length, "head")

    ram = union(ranges(banks))
    need(ram, "no banks")
    devices = ranges(mmio)
    need(not any(intersect(ram, d) for d in devices), "MMIO overlap")
    need(isinstance(requests, list), "request list")
    reserved = ranges(fixed)
    for request in requests:
        need(isinstance(request, dict) and set(request) == {"size", "alignment", "windows", "placement"},
             "request fields")
        place = request["placement"]
        need(place is not None, "unplaced request")
        pair = span(place, request["size"])
        step = integer(request["alignment"])
        need(step and not step & (step - 1) and place % step == 0, "request alignment")
        need(any(a <= place and pair[1] <= b for a, b in ranges(request["windows"])), "request window")
        reserved.append(pair)
    owned = ranges(owners)
    claims = sorted(reserved + owned)
    need(all(b <= c for (_, b), (c, _) in zip(claims, claims[1:])), "ownership collision")
    need(all(any(a <= x < y <= b for a, b in ram) for x, y in claims), "outside RAM")
    # Only complete pages with explicit ownership can survive. A hole is never owned.
    runs = page_runs(intersect(owned, (lo, hi)), page)
    need(runs and runs[0][0] == lo and runs[0][1] >= lo + head, "discontinuous head")
    holes = []
    cursor = lo
    for start, end in runs:
        if start > cursor:
            holes.append((cursor, start))
        cursor = end
    if cursor < hi:
        holes.append((cursor, hi))
    claim = ranges(excluded)
    need(all(a % page == b % page == 0 for a, b in claim), "exclusion alignment")
    need(len(claim) <= slots, "lossless slot budget")
    need(union(claim) == holes, "exclusions disagree")
    return dict(whole_owned_bytes=total(runs), excluded_bytes=total(holes),
                exclusion_runs=len(holes), handoff_allowed=False)

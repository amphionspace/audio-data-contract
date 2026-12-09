"""Mixture interval of one source window given each speaker's enrollment span (shared by select.py / stats)."""

MIN_MIX = 8.0


def busy_blocks(turns, w0, w1):
    blocks = []
    for s, e, *_ in sorted(turns):
        s, e = max(s, w0), min(e, w1)
        if blocks and s <= blocks[-1][1]:
            blocks[-1][1] = max(blocks[-1][1], e)
        else:
            blocks.append([s, e])
    return blocks


def overlap_seconds(turns, a, b):
    """Seconds in [a, b] where >= 2 distinct speakers have a turn open; per-speaker speech and overlapped speech."""
    ev = []
    for s, e, spk, _ in turns:
        s, e = max(s, a), min(e, b)
        if e > s:
            ev += [(s, 1, spk), (e, -1, spk)]
    ev.sort(key=lambda x: (x[0], x[1]))
    open_, last, ov = {}, a, 0.0
    own, own_ov = {}, {}
    for t, d, spk in ev:
        active = [k for k, v in open_.items() if v > 0]
        if t > last:
            if len(active) >= 2:
                ov += t - last
            for k in active:
                own[k] = own.get(k, 0.0) + t - last
                if len(active) >= 2:
                    own_ov[k] = own_ov.get(k, 0.0) + t - last
        last = t
        open_[spk] = open_.get(spk, 0) + d
    return ov, own, own_ov


def choose_interval(c, enroll):
    """Longest run of busy blocks in the window that avoids every enrollment span (enroll: {spk: [s, e]}).
    Boundaries sit in the silent gaps (gap midpoints next to a removed block, window edges otherwise).
    Returns (a, b) or None."""
    w0, w1 = c["window_start"], c["window_end"]
    blocks = busy_blocks(c["turns"], w0, w1)
    bad = [any(s < sp[1] + 0.1 and e > sp[0] - 0.1 for sp in enroll.values() if sp) for s, e in blocks]
    best, i = None, 0
    while i < len(blocks):
        if bad[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(blocks) and not bad[j + 1]:
            j += 1
        a = w0 if i == 0 else (blocks[i - 1][1] + blocks[i][0]) / 2
        b = w1 if j == len(blocks) - 1 else (blocks[j][1] + blocks[j + 1][0]) / 2
        if i > 0 and not bad[i - 1]:
            a = w0
        if best is None or b - a > best[1] - best[0]:
            best = (round(a, 3), round(b, 3))
        i = j + 1
    if best is None or best[1] - best[0] < MIN_MIX:
        return None
    return best


PAD_MAX = 1.0  # at most this much silence kept before the first / after the last block of a chunk


def chunk_intervals(c, enroll, max_len, min_len=MIN_MIX):
    """Full run: tile every run of busy blocks that avoids all enrollment spans into consecutive chunks of at most
    `max_len` seconds, cut only in silent gaps (gap midpoints, at most PAD_MAX from speech). A single busy block
    longer than `max_len` cannot be cut without splitting an utterance and is skipped. Returns [(a, b), ...]."""
    w0, w1 = c["window_start"], c["window_end"]
    blocks = busy_blocks(c["turns"], w0, w1)
    bad = [any(s < sp[1] + 0.1 and e > sp[0] - 0.1 for sp in enroll.values() if sp) for s, e in blocks]
    out, i = [], 0
    while i < len(blocks):
        if bad[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(blocks) and not bad[j + 1]:
            j += 1

        def before(k):
            edge = w0 if k == 0 else (blocks[k - 1][1] + blocks[k][0]) / 2
            return max(edge, blocks[k][0] - PAD_MAX)

        def after(k):
            edge = w1 if k == len(blocks) - 1 else (blocks[k][1] + blocks[k + 1][0]) / 2
            return min(edge, blocks[k][1] + PAD_MAX)

        k = i
        while k <= j:
            a = before(k)
            if after(k) - a > max_len:
                k += 1
                continue
            e = k
            while e + 1 <= j and after(e + 1) - a <= max_len:
                e += 1
            b = after(e)
            # an enrollment span can run into the silent gap next to the chunk (own turns joined across a short
            # pause): keep the chunk boundary outside it
            for sp in enroll.values():
                if sp and blocks[k][0] >= sp[1] > a:
                    a = sp[1]
                if sp and blocks[e][1] <= sp[0] < b:
                    b = sp[0]
            if b - a >= min_len:
                out.append((round(a, 3), round(b, 3)))
            k = e + 1
        i = j + 1
    return out

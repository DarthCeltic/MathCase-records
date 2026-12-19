import os, sys, time, json, ctypes
from ctypes import wintypes
from array import array
from datetime import datetime

def one_core():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.GetProcessAffinityMask.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
    k.SetProcessAffinityMask.argtypes = [wintypes.HANDLE, ctypes.c_size_t]
    p = k.GetCurrentProcess()
    a, b = ctypes.c_size_t(), ctypes.c_size_t()
    if not k.GetProcessAffinityMask(p, ctypes.byref(a), ctypes.byref(b)) or not a.value:
        raise OSError(ctypes.get_last_error())
    bit = a.value & -a.value
    if not k.SetProcessAffinityMask(p, bit):
        raise OSError(ctypes.get_last_error())
    return bit

REV = bytes(int(f"{i:08b}"[::-1], 2) for i in range(256))
def reverse(v, n):
    width = (n + 7) >> 3
    return int.from_bytes(v.to_bytes(width, "little").translate(REV), "big") >> (8*width-n)

def plain(remaining, me, opp, first):
    if not remaining:
        return (me > opp) - (me < opp)
    if me + sum(remaining) < opp:
        return -1
    best = -1
    for i, x in enumerate(remaining):
        rest = remaining[:i] + remaining[i+1:]
        v = -plain(rest, opp, me+x, False) if first or me+x >= opp else plain(rest, me+x, opp, False)
        best = max(best, v)
        if best == 1:
            break
    return best

def solve(n, deadline):
    start = time.perf_counter()
    total = n*(n+1)//2
    if n == 0:
        return dict(value=0, options=[], seconds=0.0, bytes=0)
    size = 1 << n
    sums = array("H", [0]) * size
    offsets = array("I", [0]) * (size+1)
    for m in range(1, size):
        if m & 1048575 == 0 and time.time() >= deadline:
            raise TimeoutError("deadline during indexing")
        bit = m & -m
        sums[m] = sums[m ^ bit] + bit.bit_length()
    for m in range(size):
        offsets[m+1] = offsets[m] + 2*((total-sums[m])//8+1)
    estimated = offsets[-1] + len(sums)*2 + len(offsets)*4 + 96*1024**2
    if estimated > 1900*1024**2:
        raise MemoryError(f"estimated {estimated} bytes exceeds 1900 MiB")
    store = bytearray(offsets[-1])
    view = memoryview(store)
    masks = [(1 << (s+1))-1 for s in range(total+1)]
    widths = [s//8+1 for s in range(total+1)]
    lows = [[(1 << max(0, (s-x+1)//2))-1 for x in range(n+1)] for s in range(total+1)]
    # At mask=0 all numbers are taken and the terminal score is sign(d).
    w = ((1 << (total+1))-1) ^ ((1 << (total//2+1))-1)
    l = (1 << ((total+1)//2))-1
    width = widths[total]
    store[0:width] = w.to_bytes(width, "little")
    store[width:2*width] = l.to_bytes(width, "little")
    for m in range(1, size):
        if m & 4095 == 0 and time.time() >= deadline:
            raise TimeoutError(f"deadline at mask {m}/{size}")
        s = total-sums[m]
        full = masks[s]
        width = widths[s]
        win, loss = 0, full
        avail = m
        while avail:
            bit = avail & -avail
            avail ^= bit
            x = bit.bit_length()
            child = m ^ bit
            off = offsets[child]
            cw = widths[s+x]
            w = int.from_bytes(view[off:off+cw], "little")
            l = int.from_bytes(view[off+cw:off+2*cw], "little")
            low = lows[s][x]
            high = full ^ low
            win |= ((w >> x) & low) | (reverse(l & full, s+1) & high)
            loss &= ((l >> x) & low) | (reverse(w & full, s+1) & high)
            if win == full:
                loss = 0
                break
        off = offsets[m]
        store[off:off+width] = win.to_bytes(width, "little")
        store[off+width:off+2*width] = loss.to_bytes(width, "little")
    # At the initial position the first pick always passes the turn.
    options = []
    for x in range(1, n+1):
        m = (size-1) ^ (1 << (x-1))
        off = offsets[m]
        width = widths[x]
        w = int.from_bytes(view[off:off+width], "little") & 1
        l = int.from_bytes(view[off+width:off+2*width], "little") & 1
        options.append(-1 if w else 1 if l else 0)
    return dict(value=max(options), options=options, seconds=round(time.perf_counter()-start,3), bytes=estimated)

def main():
    affinity = one_core()
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        prior = json.load(f)
    out = open(sys.argv[2], "a", encoding="utf-8", buffering=1)
    print(json.dumps(dict(event="start", affinity=affinity, time=datetime.now().astimezone().isoformat())), flush=True)
    for n in range(0, 11):
        a = solve(n, time.time()+7200)
        assert a["value"] == plain(tuple(range(1,n+1)),0,0,True), n
        assert a["value"] == prior["results"][str(n)]["value"], n
        if n in (3,4):
            assert a["options"] == prior["controls"][str(n)]["first_pick_values"], n
    print(json.dumps(dict(event="plain_controls", range="0..10", passed=True)), flush=True)
    stop = datetime.now().astimezone().replace(hour=17, minute=0, second=0, microsecond=0).timestamp()
    previous = None
    for n in range(21):
        if time.time() >= stop:
            print(json.dumps(dict(event="stop", reason="17:00")), flush=True)
            return
        result = solve(n, min(stop,time.time()+7200))
        assert result["value"] == prior["results"][str(n)]["value"], n
        row = dict(n=n, control=True, **result)
        out.write(json.dumps(row)+"\n")
        print(json.dumps({k:row[k] for k in ("n","value","seconds")}), flush=True)
        previous = result["seconds"]
    print(json.dumps(dict(event="controls_complete", range="0..20")), flush=True)
    for n in range(21, 27):
        total = n*(n+1)//2
        estimate_bytes = ((1 << n)*2*(total//16+2) + (1 << n)*6 + 96*1024**2)
        predicted = previous * 2 * n/(n-1)
        if estimate_bytes > 1900*1024**2:
            print(json.dumps(dict(event="stop", reason="memory_limit", next_n=n, estimated_bytes=estimate_bytes)), flush=True)
            out.write(json.dumps(dict(event="stop", reason="memory_limit", next_n=n, estimated_bytes=estimate_bytes))+"\n")
            return
        if predicted > 7200 or time.time()+predicted > stop:
            print(json.dumps(dict(event="stop", reason="time_estimate", next_n=n, estimated_seconds=round(predicted,1))), flush=True)
            out.write(json.dumps(dict(event="stop", reason="time_estimate", next_n=n, estimated_seconds=round(predicted,1)))+"\n")
            return
        print(json.dumps(dict(event="start_n", n=n, predicted_seconds=round(predicted,1), estimated_bytes=estimate_bytes)), flush=True)
        try:
            result = solve(n, min(stop,time.time()+7200))
        except (TimeoutError, MemoryError) as e:
            row = dict(event="stop", reason=str(e), incomplete_n=n)
            out.write(json.dumps(row)+"\n")
            print(json.dumps(row), flush=True)
            return
        row = dict(n=n, control=False, even_total=total%2==0, **result)
        out.write(json.dumps(row)+"\n")
        print(json.dumps(row), flush=True)
        if row["even_total"] and row["value"] != 0:
            print(json.dumps(dict(event="candidate_stop", n=n)), flush=True)
            return
        previous = result["seconds"]
    print(json.dumps(dict(event="stop", reason="implementation_limit")), flush=True)

if __name__ == "__main__":
    main()

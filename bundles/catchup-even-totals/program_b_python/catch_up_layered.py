import sys, time, json, ctypes, math
from ctypes import wintypes
from array import array
from datetime import datetime

def one_core():
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    k.GetCurrentProcess.restype=wintypes.HANDLE
    k.GetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(ctypes.c_size_t)]
    k.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t]
    p=k.GetCurrentProcess()
    a,b=ctypes.c_size_t(),ctypes.c_size_t()
    if not k.GetProcessAffinityMask(p,ctypes.byref(a),ctypes.byref(b)) or not a.value:
        raise OSError(ctypes.get_last_error())
    bit=a.value & -a.value
    if not k.SetProcessAffinityMask(p,bit):
        raise OSError(ctypes.get_last_error())
    return bit

REV=bytes(int(f"{i:08b}"[::-1],2) for i in range(256))
def reverse(v,n):
    width=(n+7)//8
    return int.from_bytes(v.to_bytes(width,"little").translate(REV),"big") >> (8*width-n)

def estimate(n):
    total=n*(n+1)//2
    prev=peak=0
    for k in range(n):
        stride=2*((total-k*(k+1)//2)//16+1)
        b=math.comb(n,k)*stride
        peak=max(peak,prev+b)
        prev=b
    return peak+96*1024**2

def solve(n,deadline):
    start=time.perf_counter()
    if n==0:
        return dict(value=0,options=[],seconds=0.0,estimated_bytes=0)
    if estimate(n)>1900*1024**2:
        raise MemoryError(f"estimated {estimate(n)} bytes exceeds 1900 MiB")
    total=n*(n+1)//2
    h=n//2
    lowmask=(1<<h)-1
    lowcount=1<<h
    highcount=1<<(n-h)
    losum=array("H",[0])*lowcount
    hisum=array("H",[0])*highcount
    lorank=array("I",[0])*lowcount
    for m in range(1,lowcount):
        b=m & -m
        losum[m]=losum[m^b]+b.bit_length()
    for m in range(1,highcount):
        b=m & -m
        hisum[m]=hisum[m^b]+h+b.bit_length()
    counts=[0]*(h+1)
    for m in range(lowcount):
        k=m.bit_count()
        lorank[m]=counts[k]
        counts[k]+=1
    binoms=[math.comb(h,j) for j in range(h+1)]
    base=[array("I",[0])*highcount for _ in range(n)]
    for k in range(n):
        count=0
        for hi in range(highcount):
            base[k][hi]=count
            r=k-hi.bit_count()
            if 0<=r<=h:
                count+=binoms[r]
    # Only positions with the player to move behind or tied are reachable.
    # Store win/loss bits for d=-s,-s+2,...,0, where s is the taken sum.
    fulls=[(1<<(s//2+1))-1 for s in range(total+1)]
    lows=[[(1<<max(0,(s-x+1)//2))-1 for x in range(n+1)] for s in range(total+1)]
    def rank(m,k):
        return base[k][m>>h]+lorank[m & lowmask]
    prev_stride=2*(total//16+1)
    prev=bytearray(prev_stride)
    width=prev_stride//2
    prev[width:2*width]=((1<<((total+1)//2))-1).to_bytes(width,"little")
    for k in range(1,n):
        stride=2*((total-k*(k+1)//2)//16+1)
        width=stride//2
        pw=prev_stride//2
        pv=memoryview(prev)
        curr=bytearray(math.comb(n,k)*stride)
        cv=memoryview(curr)
        m=(1<<k)-1
        limit=1<<n
        idx=0
        while m<limit:
            if idx & 8191 == 0 and time.time()>=deadline:
                raise TimeoutError(f"deadline at layer {k}, rank {idx}")
            s=total-losum[m & lowmask]-hisum[m>>h]
            full=fulls[s]
            bits=s//2+1
            shift=(s+1)//2
            win,loss=0,full
            avail=m
            while avail:
                b=avail & -avail
                avail ^= b
                x=b.bit_length()
                child=m^b
                off=rank(child,k-1)*prev_stride
                w=int.from_bytes(pv[off:off+pw],"little")
                l=int.from_bytes(pv[off+pw:off+2*pw],"little")
                low=lows[s][x]
                high=full ^ low
                win |= ((w>>x)&low) | (reverse((l>>shift)&full,bits)&high)
                loss &= ((l>>x)&low) | (reverse((w>>shift)&full,bits)&high)
                if win==full:
                    loss=0
                    break
            off=idx*stride
            cv[off:off+width]=win.to_bytes(width,"little")
            cv[off+width:off+stride]=loss.to_bytes(width,"little")
            idx+=1
            b=m & -m
            r=m+b
            m=(((r^m)>>2)//b)|r
        assert idx==math.comb(n,k)
        del pv,cv
        prev=curr
        prev_stride=stride
    pw=prev_stride//2
    options=[]
    for x in range(1,n+1):
        child=((1<<n)-1)^(1<<(x-1))
        off=rank(child,n-1)*prev_stride
        w=int.from_bytes(prev[off:off+pw],"little")&1
        l=int.from_bytes(prev[off+pw:off+2*pw],"little")&1
        options.append(-1 if w else 1 if l else 0)
    return dict(value=max(options),options=options,seconds=round(time.perf_counter()-start,3),estimated_bytes=estimate(n))

def main():
    affinity=one_core()
    with open(sys.argv[1],encoding="utf-8-sig") as f:
        rows=[json.loads(line) for line in f if line.strip()]
    done={r["n"]:r for r in rows if "n" in r and "value" in r}
    print(json.dumps(dict(event="start_layered",affinity=affinity,time=datetime.now().astimezone().isoformat())),flush=True)
    # Validate layer indexing and reachable-state reduction against saved runs.
    for n in range(0,13):
        r=solve(n,time.time()+7200)
        assert r["value"]==done[n]["value"] and r["options"]==done[n]["options"],n
    print(json.dumps(dict(event="layered_controls",range="0..12",passed=True)),flush=True)
    stop=datetime.now().astimezone().replace(hour=17,minute=0,second=0,microsecond=0).timestamp()
    with open(sys.argv[1],"a",encoding="utf-8",buffering=1) as out:
        n=max(done)+1
        previous=done[n-1]["seconds"]
        while time.time()<stop:
            predicted=previous*2*n/(n-1)
            if predicted>7200:
                row=dict(event="stop",reason="time_estimate",next_n=n,estimated_seconds=round(predicted,1))
                out.write(json.dumps(row)+"\n")
                print(json.dumps(row),flush=True)
                return
            if estimate(n)>1900*1024**2:
                row=dict(event="stop",reason="memory_limit",next_n=n,estimated_bytes=estimate(n),estimated_seconds=round(predicted,1))
                out.write(json.dumps(row)+"\n")
                print(json.dumps(row),flush=True)
                return
            print(json.dumps(dict(event="start_n",n=n,estimated_seconds=round(predicted,1),estimated_bytes=estimate(n))),flush=True)
            try:
                r=solve(n,min(stop,time.time()+7200))
            except (TimeoutError,MemoryError) as e:
                row=dict(event="stop",reason=str(e),incomplete_n=n)
                out.write(json.dumps(row)+"\n")
                print(json.dumps(row),flush=True)
                return
            row=dict(n=n,control=False,even_total=(n*(n+1)//2)%2==0,**r)
            out.write(json.dumps(row)+"\n")
            print(json.dumps(row),flush=True)
            if row["even_total"] and row["value"]!=0:
                print(json.dumps(dict(event="candidate_stop",n=n)),flush=True)
                return
            previous=r["seconds"]
            n+=1
        print(json.dumps(dict(event="stop",reason="17:00")),flush=True)

if __name__=="__main__":
    main()

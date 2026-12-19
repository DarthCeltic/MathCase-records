# Catch-Up exact solver (clean-room)

Build: `go build -o fast.exe ./fast` and `go build -o naive.exe ./naive`
Run: `./fast.exe LO HI` prints one line per N: N, N(N+1)/2, value, first-pick vector (player 1 view).
Test: `sh test.sh` checks fast and naive agree for N = 0..12.

Method:
1. State = (set of numbers left as a bitmask, deficit d = opponent score - mover score >= 0), value from the mover's side.
2. The mover takes k: new gap = k - d. If the set is empty, the value is sign(gap).
3. If gap >= 0 the turn ends: value = -solve(rest, gap). If gap < 0 the mover continues: solve(rest, -gap).
4. Opening: player 1 takes k, then the opponent is the mover with deficit k.
5. Exact: the future depends only on (numbers left, deficit); totals are fixed by the set.
6. Memoised depth-first search with a cut-off at the first winning move (does not change values).
7. Table: 2 bits per state, index = mask * (N/2+1) + deficit/2 (deficit parity is fixed by the mask).
8. Memory = 2^N * (N/2+1) * 2 bits: N=18 about 0.7 MB, N=27 about 0.47 GB, N=28 about 1.0 GB.
9. Single thread; time grows steeply in N (N=18 takes 0.03 s); N=27/28 estimated minutes to tens of minutes.
10. Naive checker: plain recursion over scores and turns straight from the rules, no memo.

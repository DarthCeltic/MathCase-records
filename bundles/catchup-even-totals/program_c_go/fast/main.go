// Exact Catch-Up solver. State = (remaining-number bitmask, deficit) from the
// point of view of the player who must move; value in {-1,0,+1} for that player.
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

var (
	n     int
	full  uint32
	rows  int      // deficit slots per mask
	table []uint64 // 2 bits per state, 32 states per word; 0 unknown, 1 loss, 2 draw, 3 win
)

func sign(x int) int {
	if x > 0 {
		return 1
	}
	if x < 0 {
		return -1
	}
	return 0
}

// solve: mask = numbers left (nonzero), deficit = opponent - mover >= 0.
// Returns value for the mover.
func solve(mask uint32, deficit int) int {
	idx := uint64(mask)*uint64(rows) + uint64(deficit>>1)
	w, sh := idx>>5, (idx&31)*2
	if v := (table[w] >> sh) & 3; v != 0 {
		return int(v) - 2
	}
	best := -2
	for m := mask; m != 0; m &= m - 1 {
		bit := m & -m
		k := 0
		for t := bit; t > 1; t >>= 1 {
			k++
		}
		k++ // number taken
		rest := mask ^ bit
		nd := k - deficit // mover score minus opponent score after the take
		var v int
		if rest == 0 {
			v = sign(nd)
		} else if nd >= 0 {
			v = -solve(rest, nd) // turn passes; opponent is behind or level by nd
		} else {
			v = solve(rest, -nd) // still behind: keep taking
		}
		if v > best {
			best = v
			if best == 1 {
				break
			}
		}
	}
	table[w] |= uint64(best+2) << sh
	return best
}

func run(N int) (int, []int) {
	n = N
	if N == 0 {
		return 0, nil
	}
	full = uint32(1)<<uint(N) - 1
	rows = N/2 + 1
	states := (uint64(1) << uint(N)) * uint64(rows)
	table = make([]uint64, (states+31)/32)
	fp := make([]int, N)
	val := -2
	for k := 1; k <= N; k++ {
		rest := full ^ (1 << uint(k-1))
		if rest == 0 {
			fp[k-1] = 1
		} else {
			fp[k-1] = -solve(rest, k)
		}
		if fp[k-1] > val {
			val = fp[k-1]
		}
	}
	table = nil
	return val, fp
}

func main() {
	lo, hi := 0, 12
	if len(os.Args) == 3 {
		lo, _ = strconv.Atoi(os.Args[1])
		hi, _ = strconv.Atoi(os.Args[2])
	}
	for N := lo; N <= hi; N++ {
		v, fp := run(N)
		s := make([]string, len(fp))
		for i, x := range fp {
			s[i] = strconv.Itoa(x)
		}
		fmt.Printf("%d\t%d\t%d\t[%s]\n", N, N*(N+1)/2, v, strings.Join(s, ","))
	}
}

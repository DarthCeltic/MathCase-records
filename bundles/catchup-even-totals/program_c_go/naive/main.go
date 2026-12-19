// Deliberately naive Catch-Up checker: plain recursion on the rules, no memo.
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

// play: avail[i] says number i+1 is left. score[p] scores. p to move.
// first: true only for the very first take. Returns outcome for player 0 (+1/0/-1).
func play(avail []bool, left int, score [2]int, p int, first bool) int {
	if left == 0 {
		switch {
		case score[0] > score[1]:
			return 1
		case score[0] < score[1]:
			return -1
		}
		return 0
	}
	best := -2
	for i := range avail {
		if !avail[i] {
			continue
		}
		avail[i] = false
		score[p] += i + 1
		var r int
		if first || score[p] >= score[1-p] {
			r = play(avail, left-1, score, 1-p, false) // turn ends
		} else {
			r = play(avail, left-1, score, p, false) // keep taking
		}
		score[p] -= i + 1
		avail[i] = true
		// player 0 maximises r, player 1 minimises it
		if p == 0 {
			if r > best {
				best = r
			}
		} else {
			if best == -2 || r < best {
				best = r
			}
		}
	}
	return best
}

func main() {
	lo, hi := 0, 12
	if len(os.Args) == 3 {
		lo, _ = strconv.Atoi(os.Args[1])
		hi, _ = strconv.Atoi(os.Args[2])
	}
	for N := lo; N <= hi; N++ {
		avail := make([]bool, N)
		for i := range avail {
			avail[i] = true
		}
		fp := make([]string, N)
		val := 0
		for k := 1; k <= N; k++ {
			avail[k-1] = false
			var sc [2]int
			sc[0] = k
			var r int
			if N == 1 {
				r = 1
			} else {
				r = play(avail, N-1, sc, 1, false)
			}
			avail[k-1] = true
			fp[k-1] = strconv.Itoa(r)
			if k == 1 || r > val {
				val = r
			}
		}
		fmt.Printf("%d\t%d\t%d\t[%s]\n", N, N*(N+1)/2, val, strings.Join(fp, ","))
	}
}

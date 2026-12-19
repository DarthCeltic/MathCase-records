#!/bin/sh
# Builds both programs and checks that they agree for N = 0..12.
go build -o fast.exe ./fast && go build -o naive.exe ./naive || exit 1
./fast.exe 0 12 > fast_0-12.txt
./naive.exe 0 12 > naive_0-12.txt
cmp fast_0-12.txt naive_0-12.txt && echo AGREE

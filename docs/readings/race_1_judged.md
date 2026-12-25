# Which ways of running the laws a283415b and ad81c988 at N=64 reach the law's end sooner than the quiet engine, and which are worth nothing?

The same seeds for every way, each to the law's lowest energy on a closed sheet or to the time given, in the processor's own seconds. The race counts the energy of the last graph again and reads its sheet itself, so no way says of itself that it ended. A seed that did not end is longer than its time and never equal to it.

On Intel(R) Xeon(R) Processor @ 2.10GHz, two seeds at a time, one on each core.

In brackets: where the 90% interval begins and ends. "Over" is a seed that did not end in the time given.

**`a283415b`**, 30 seeds, 300 seconds each, lowest energy told by the program

| way | keeps | ended | seconds, middle seed | seconds, nine in ten by | changes, middle seed | changes, nine in ten by | times as fast, middle | times as fast, nine in ten | sooner than quiet | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| plain | the same way | 30 of 30 | 5.37 (4.75 to 10.1) | 26.4 (22.4 to 267) | 4,338 (3,451 to 4,671) | 12,458 (6,509 to 15,666) | 1.12 (0.594 to 1.52) | 0.408 (0.0365 to 0.745) | 51% | no difference shown |
| quiet | the same way | 30 of 30 | 6.03 (5.33 to 7.93) | 10.8 (8.55 to 24.2) | 3,972 (2,673 to 6,473) | 12,215 (8,744 to 43,184) |  |  |  |  |
| shuttled | the same way | 30 of 30 | 6.55 (4.93 to 7.54) | 12.2 (8.68 to 84.7) | 1,975 (1,556 to 2,403) | 5,395 (2,848 to 36,431) | 0.921 (0.785 to 1.48) | 0.882 (0.435 to 1.37) | 55% | no difference shown |
| tempered | the same ends | 30 of 30 | 4.01 (3.29 to 5.29) | 9.73 (6.74 to 12) | 32,372 (27,558 to 37,818) | 66,037 (48,273 to 80,615) | 1.5 (1.13 to 2.14) | 1.1 (0.835 to 1.88) | 73% | faster |
| tempered_turned | the same ends | 30 of 30 | 27 (18.4 to 31.1) | 60.3 (43.9 to 72.9) | 42,477 (31,829 to 52,364) | 89,790 (65,804 to 114,795) | 0.223 (0.185 to 0.364) | 0.178 (0.131 to 0.281) | 6% | slower |
| turned | the same ends | 30 of 30 | 16.5 (10.1 to 23.1) | 104 (42 to 291) | 3,873 (2,831 to 5,839) | 13,347 (6,535 to 65,753) | 0.365 (0.259 to 0.659) | 0.104 (0.0377 to 0.315) | 21% | slower |

- plain ended on: 14 a closed sheet of squares: a torus, 8 steps round and 8 long; 6 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 3 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 3 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 2 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 1 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 1 a closed sheet of squares: a Klein bottle, 5 steps round and 12.8 long
- quiet ended on: 5 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 5 a closed sheet of squares: a torus, 8 steps round and 8 long; 5 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 4 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 3 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 3 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 2 a closed sheet of squares: a torus, 11 steps round and 5.82 long; 2 a closed sheet of squares: a Klein bottle, 5 steps round and 12.8 long; 1 a closed sheet of squares: a torus, 5 steps round and 12.8 long
- shuttled ended on: 10 a closed sheet of squares: a torus, 8 steps round and 8 long; 6 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 4 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 3 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 3 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 2 a closed sheet of squares: a torus, 5 steps round and 12.8 long; 1 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 1 a closed sheet of squares: a Klein bottle, 5 steps round and 12.8 long
- tempered ended on: 14 a closed sheet of squares: a torus, 8 steps round and 8 long; 4 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 4 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 2 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 2 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 1 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 1 a closed sheet of squares: a torus, 11 steps round and 5.82 long; 1 a closed sheet of squares: a torus, 8 steps round and 5 long and a closed sheet of squares: a torus, 6 steps round and 4 long; 1 a closed sheet of squares: a Klein bottle, 5 steps round and 12.8 long
- tempered_turned ended on: 9 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 6 a closed sheet of squares: a torus, 8 steps round and 8 long; 3 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 3 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 3 a closed sheet of squares: a torus, 5 steps round and 12.8 long; 3 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 2 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 1 a closed sheet of squares: a torus, 11 steps round and 5.82 long
- turned ended on: 12 a closed sheet of squares: a torus, 8 steps round and 8 long; 6 a closed sheet of squares: a torus, 10 steps round and 6.4 long; 4 a closed sheet of squares: a torus, 9 steps round and 7.11 long; 3 a closed sheet of squares: a Klein bottle, 8 steps round and 8 long; 2 a closed sheet of squares: a torus, 6 steps round and 10.67 long; 1 a closed sheet of squares: a Klein bottle, 5 steps round and 12.8 long; 1 a closed sheet of squares: a torus, 7 steps round and 9.14 long; 1 a closed sheet of squares: a torus, 5 steps round and 12.8 long

**`ad81c988`**, 30 seeds, 300 seconds each, lowest energy told by hand

| way | keeps | ended | seconds, middle seed | seconds, nine in ten by | changes, middle seed | changes, nine in ten by | times as fast, middle | times as fast, nine in ten | sooner than quiet | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| quiet | the same way | 12 of 30 | not ended (256 to not ended) | not ended (not ended to not ended) | not ended (7,321,722 to not ended) | not ended (not ended to not ended) |  |  |  |  |
| shuttled | the same way | 9 of 30 | not ended (not ended to not ended) | not ended (not ended to not ended) | not ended (not ended to not ended) | not ended (not ended to not ended) | 1.35 (0.802 to 1.75) by tries passed | over 0 (0 to any) | 58% | no difference shown |
| tempered | the same ends | 0 of 30 | not ended (not ended to not ended) | not ended (not ended to not ended) | not ended (not ended to not ended) | not ended (not ended to not ended) | over 0 (0 to any) | over 0 (0 to any) | 30% | no difference shown |
| tempered_turned | the same ends | 30 of 30 | 6.24 (4.12 to 10.4) | 14.8 (11.3 to 28.9) | 512,988 (388,871 to 634,564) | 1,149,172 (901,443 to 2,198,533) | over 48.1 (29.1 to any) | over 20.2 (12.1 to any) | 100% | faster |
| turned | the same ends | 21 of 30 | 18.5 (14.5 to 174) | not ended (not ended to not ended) | 692,606 (387,495 to 6,500,105) | not ended (not ended to not ended) | over 16.2 (1.73 to any) | over 0 (0 to any) | 77% | faster |

- quiet ended on: 7 a closed sheet of triangles: a torus; 5 a closed sheet of triangles: a Klein bottle
- shuttled ended on: 4 a closed sheet of triangles: a Klein bottle; 4 a closed sheet of triangles: a torus; 1 a closed sheet of triangles: a torus and a closed sheet of triangles: a torus
- tempered ended on: nothing
- tempered_turned ended on: 23 a closed sheet of triangles: a Klein bottle; 7 a closed sheet of triangles: a torus
- turned ended on: 18 a closed sheet of triangles: a Klein bottle; 2 a closed sheet of triangles: a torus; 1 a closed sheet of triangles: a torus and a closed sheet of triangles: a Klein bottle

# Reading study 196 on its only bundle

`study_196_2026-12-23T11-25-48+0100`, made on 1134 and sent on 2026-12-23 at 11:49, when the operator closed the folder for study 198. 3,304 laws, 260,909 runs of one start each, 122.9 core hours in chains. The laws are campaign 0's
blind draw (3,054, of which the first 671 had ended in order) and the 250 laws of the compact dex 195, checked again as campaign 3.

    python3 tools/study_196_reading.py <bundle>     # Q1 to Q8
    python3 tools/told_ahead.py <bundle>
    python3 tools/fleet_reading.py <bundle>

## Its bars

| bar | what it says | read |
|---|---|---|
| Q1 | a run is one start | holds: 260,909 runs |
| Q2 | no size of a start runs shorter than a smaller one | holds: none missed of 98,686 |
| Q3 | every chain's counts add up | holds: 260,909 chains, no identity broken |
| Q4 | every stored mean is its seeds' | **the reader says it fails**: 37 of 43,577 differ. See below: it does not |
| Q5 | the blind draw takes only what nothing else waits for | holds: 0.30 of 139.5 core hours given up |
| Q6 | no gate that holds stops a law that scores | holds: 2,423 stopped, none scoring |
| Q7 | laws score as often as in 193's draw | not judged before 10,000: 5 of 671, where 193's rate gives 5.7 |
| Q8 | no law grows a plane from nothing | not judged before 10,000: the largest dimension from empty or random is 1.16 |

**Q4.** The 37 are of 14 starts, and in every one of the 14 a seed ended after 11:25:48, the moment the bundle began to be written: the bundle had taken the summary before and took the seed's chain after. In all 14 the stored mean is
exactly that of the runs that had ended before (checked on each start's reach). No mean is wrong. The log that a folder makes since 1135 reads every table
in one snapshot, so it cannot happen there; the reader stays as it was committed.

## What was told of its runs

- **10,669 runs were proved unable to move, and none did.** They took 0.8 core hours of 122.9: since 1123 a start runs by itself.
- **How long a run takes was told typically within 1.09 times at N=4,096**, nine in ten within 1.83; at 65,536 within 1.17 and 1.71.
- **None of 1,021 runs told as settled could have ended sooner**: their run is no longer than it needs to be.

## Where the time went

| N | attempts | wall hours | core hours in chains |
|---|---|---|---|
| 64 | 83,484 | 8.5 | 3.0 |
| 256 | 70,207 | 7.7 | 3.2 |
| 1,024 | 71,071 | 15.5 | 11.4 |
| 4,096 | 28,199 | 29.9 | 27.4 |
| 16,384 | 5,297 | 17.4 | 15.5 |
| 65,536 | 3,214 | 60.6 | 62.4 |

At the two smallest sizes most of a run's time is what stands around it, about a quarter of a second. A faster engine leaves that as it is.

**Rust's times for the engine that comes after it.** Campaign 3 is the dex's check: 19,713 runs, 14.0 core hours in chains, on the operator's machine. 198 makes the same runs again on the same seeds with the vector engine, so the two
can be set side by side run by run.

## Do the seeds of a start end the same way?

First counted here (`docs/roadmap/science/known_before_it_runs.md`, the plan's third line). A start is split where its three seeds do not all end in the same word (at the cap, empty, half its lattice kept, strings, pieces, a web).

| N | starts of the blind draw | split | starts of the dex's 250 laws | split |
|---|---|---|---|---|
| 64 | 24,176 | 6.2% | 1,608 | 11.8% |
| 256 | 21,365 | 2.8% | 1,496 | 6.4% |
| 1,024 | 20,257 | 0.5% | 1,480 | 3.4% |
| 4,096 | 7,179 | 0.4% | 1,448 | 3.0% |
| 16,384 | 1,291 | 0.2% | 164 | none |
| 65,536 | 992 | none | | |

At N=4,096, where a class is read, 12 of 747 blind laws hold a split start, and 29 of 181 of the dex's, which are the ones that do something. Of the 76 split starts 32 are one end that lies on the line between two words. The rest mostly
lie near one too (a largest piece just under and over half, a graph just empty or not quite), and some truly go two ways: one seed runs into the cap and the others rest. **So no rule is asked for**: the class stays read from the
mean, and a start that splits is worth showing on its law's page.

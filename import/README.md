# The import folder

Put a file here and the folder's study takes it in by itself, within a minute, with no tick or button. If it is here before
the first `main.py run`, the study starts with it.

| what | its name | what is done with it |
|---|---|---|
| a law, or a list of laws | any `.json` | every law is run here from every start, from the smallest size up |
| a dex | `dex_<study>_<time>.zip`, or its unpacked folder | its laws are read in and checked here against what it records; the Dex page says how, dex by dex |
| a study bundle, called a log since 1140 | its `.zip`, or its unpacked folder | all its laws are read in and run again here, those that scored nothing too |
| a blob | `blob_<study>_<time>.zip` | the unfinished runs another folder wrote when it stopped go on from where they were |

An older `.tar.zst` is read too, where the host has `zstd`.

## A law's file

- "save JSON" on a law's page gives the law whole, its full hash first, and nothing of its runs. "save" on the Custom page
  gives the laws written there. Both can be put here as they are, and so can "save with history" and the larger files a
  law's page gave before: only the law is read from them.
- By hand, a list of laws is `[spec, ...]` or `{"laws": [{"spec": spec}, ...]}`.
- A law runs to N=4,096 unless the study's design says otherwise (203 to 256, 202 to 1,024, 200 and 201 to 65,536).
- Studies 202 and 204 do not start without the file of `a283~d3182851~babe`, which `finds/` holds. 203 maps whichever laws
  lie here, one after the other.

**`finds/` holds laws that were seen to do something worth keeping, each with what is known of it.** Nothing in it is read until it is copied up here:

    cp "import/finds/a283~d3182851~babe.json" import/

## What to know before putting something here

- **It goes first.** What is put here runs before the folder's other work, the newest file first.
- **Several files may lie here together.** A law two of them hold is run once and compared with both. The Dex page says
  which file is in hand and what the next one waits for.
- **Take a file out and its runs stop.** The readings already taken stay. Put back, it is taken up again.
- **Nothing you put here is changed or deleted.** The dex this folder writes itself goes to `export/`.

**Type: every archive the project writes is a zip; an older .tar.zst still reads where the host has zstd; a script of the tree's own puts a build into a folder; no research number moves.**

# Build 1136: zip

The operator, 2026-12-22 12:09: "Also can we ditch zst in favor of zip? ... use/pick whatever standard has most support". The fourth of ten builds approved at 13:39 (`docs/ROADMAP.md`). No schema change; it
opens a folder of 1123 to 1135 and goes over a running one.

## What changed

- **A study's bundle, a dex and a build are `.zip` files**, which any system opens with nothing installed. The tables inside were compressed already, so nothing grows: dex 195 is 35.1 MB as a zip and 34.8 as it
  was.
- **An older `.tar.zst` still reads**, in `import/` and in every tool, where the host has the `zstd` program. Where it has not, the page says so and what to do. `tools/to_zip.py` makes a zip of one, each file
  inside checked.
- **`zstd` and `zstandard` are no longer needed**: they left the lock, the host's set-up and the sandbox's.
- **`tools/apply_build.py`** puts a build into a folder: a zip or an older `.tar.zst`. It says first what it will change, asks, writes only the build's files, and leaves the database, `var/`, `import/`, `export/`
  and `video/` alone. **It takes the place of the operator's own once**: this build still comes as a `.tar.zst`, which theirs opens; the next one comes as a zip.

## Not known here

The operator's own `apply_build.py` has never been in this tree. The new one does what the pages say of theirs (one folder, its number, the question, the commit and the tag). What theirs does beyond that is not
in it.

## Code

- `infrastructure/archives.py` (new): the one place that opens, writes, unpacks or turns an archive. What a file is, its first bytes say. A path outside its folder, a link, a damaged file and one that
  unpacks past its ceiling are refused in words.
- Gone: five readers and three writers of their own (`operations/dex.py`, `reporting/study_bundle.py`, `research/bundle_layout.py`, `tools/package_release.py`, `tools/study_twice.py`,
  `tools/collect_calibration.py`, `tools/healing_scaling.py`), and 30 conditions in the tests that skipped them where `zstd` was missing.
- It lies on 1135 and on main with the other session's 143 to 149 in it; the one export of every row that 148 made is a zip here, and `research/bundle_layout.py`, which nothing calls any more, is gone.
- The frozen readers of studies 194 to 197 and `tools/floor_audit.py` are untouched; their help still says `.tar.zst`, and they read a zip.
- Tests: `test_archives_are_zip_and_an_older_one_is_still_read.py` (with a stand-in for `zstd`, so it runs anywhere), `test_a_build_is_put_into_a_folder_by_the_tree_s_own_script.py`.

## Tried

- Dex 195 as it came and as a zip made from it by `tools/to_zip.py`: the files inside, everything `operations/dex.py` reads of it and what the import page says of it are the same, by hash (1,060 laws, 735 to
  run). The compact dex of the study of dex 195 the same way: 8.4 MB, 8.2 before.
- The whole lane ran where neither the `zstd` program nor the `zstandard` package was present.

## What the operator decides

Nothing new. Merge 1135, then this. Put `apply_build.py`, sent beside this build, in place of theirs before 1137.

## Verification

5148 passed, 41 skipped in 241.79s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.04s (0:03:04)

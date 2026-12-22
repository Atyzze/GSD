**Type: fix: a film's last frame is also the thumbnail the desktop keeps for it, written by the slot that makes the film; nothing a law puts out moves.**

# Build 1132: a film's last frame, seen in the file manager

The operator, 2026-12-22 08:37, with 1129's `tools/film_covers.py` run over 195's 38 films: "the last frame looks like a knot ... and still isnt anywhere visible in the thumbnails instead we can
still see the frame as taken from around 1/3 through". The tool as mended was sent to them alone and run on those films: "was well worthwhile Id say" (08:56). "Yes" (09:05), to the fleet doing it
by itself as a build. No schema change; 1132 opens a folder of 1123 to 1131. The first reading of 196 is 1133.

## What was wrong

- **Each film had its cover, and Dolphin did not show it.** The tool looked for a cover, found one and left the film.
- The thumbnail in their picture is KDE's own (`ffmpegthumbs`), of the frame a fifth into the film: its line stands at 0.396 of the plot, where a fifth gives 0.403 and a tenth 0.310.
- **Why their Dolphin passes the cover by is not known.** `ffmpegthumbs` 23.08 and 25.12 both show it here, on a film of the same law, before and after a rename, with Dolphin 25.12 open or
  started again. So the mend does not rest on it.

## What changed

- **The last frame is written as the thumbnail itself** (`operations/film_thumbnails.py`), in the store where a file manager looks before it makes one, for the file's address, time and size.
- **The fleet writes it with each film**, before the film appears in `video/`, and when a slot starts for a film renamed or changed since.
- **Only where a desktop keeps such a store already**: a host with none is given none. It is the one thing the fleet writes outside its folder.
- **A thumbnail that cannot be made costs no film**: it is said in the film's row.
- `tools/film_covers.py` does the same for films already made, and says what the store held before.

## What it does not do

A film renamed while the folder runs shows an early frame until the folder next starts, or until the tool is run. 195's folder stays on 1122, so its films need the tool.

## How it was tried

In Dolphin 25.12 under a virtual screen, with a thumbnailer that passes covers by (`ffmpegthumbnailer` as it is installed): an early frame before; the last frame with the window open; the same
after Dolphin was started again; an early frame after a rename; the last frame after the tool was run once more. Every character of a file's name gives the address Qt writes (96 of 96).

## Code

- `operations/film_thumbnails.py` (new); `films.pictured`, `films.kept_in`, `films.keep_every_film`; `film.scaled`; `tools/film_covers.py`.
- Tests: `test_a_film_s_thumbnail_in_the_desktop_s_store_is_its_last_frame.py` (new); the films' PostgreSQL test, on a film made by a slot, renamed, and on a full disk. The film tests keep a
  store of their own, so a lane run on a desktop leaves nothing in it.
- Folded: nothing. A film's last frame is now read twice, for its cover and for its thumbnail (`docs/roadmap/cleaning/the_running_list.md`).

## Its number

It was made as 1130 on 1129 while another session made its own 1130 and 1131, so it was put on 1131 and gated again. Of the program, the tools and the tests, the three builds share no file.

The first gate, on 1129, failed on one test of 5,819, `test_the_depth_seeker_reaches_the_memory_limit.py`, which times a save and tells from it what a million nodes would take: 126 s, where 120
are allowed. Nothing here touches that save. Timed again, twelve times with this build and twelve without, it told 54 to 84 s on both: the sandbox's processor was slow for that one save. The test
stands as it was.

## What the operator decides

Merge this after #138 (1131). Nothing else is new.

## Verification

5813 passed, 41 skipped in 2658.85s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.22s (0:03:03)

**Type: pages and videos. No run, reading or class moves, and no engine: nothing a worker computes for a study is changed.**

# Build 1159: a phone plays a small version of each video

## Small videos, on a phone or tablet only (211)

The operator, 2026-12-25 17:56: on a desktop the videos of a law play all at once, on a phone that took forever. A phone had some twenty videos in sight, each at full size, and nothing of one shows before its end has come. Now every page that shows videos plays a small version there: every frame, 432 pixels wide, about a tenth of the size. The larger window plays the video itself, and a download is the video itself. On every other screen nothing changes.

**The dashboard makes the small ones by itself**, in `var/small_videos`, one at a time at the lowest priority: first those a phone has open, then the newest. One takes some seconds of one or two cores. A folder that holds many videos has them all only after a while; one that is not there yet begins to play by itself once it is made. Deleting a video in `video/` is still all it takes.

**Measured by its author** in Chromium as a phone, on a line held to 8 Mbit a second, a law's page with 21 videos: all play after 5 seconds, where 5 did in 90. No real phone was tried, nor Safari.

## What moved

- Changed: `infrastructure/film_parts.py`, `services/api/focus_route.py`, `services/api/main.py`, `resources/ui/` (`system.js`, `candidate.html`, `run.html`, `classes.js`, `custom.js`). New: `operations/small_videos.py`, two test files.
- No schema, no pin, no committed reading, no frozen source.

## Verification

6181 passed in 2587.31s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.33s (0:03:03)

# Provenance and checks

**Source.** Fruits-360, original-size branch, by Mihai Oltean (CC BY-SA 4.0). Each object was fixed on the shaft of a 3 rpm motor and filmed for one turn, and the frames are published in order. `source_map.json` gives the recording and the two frame numbers of every question.

**Images.** The two frames are the published pixels, saved as PNG with neutral names. The camera, the lamp and the background removal are those of the data set.

**Ground truth.** A spot was followed from frame to frame through the whole recording, about 1.2 degrees per step, with pyramidal Lucas-Kanade tracking checked forwards and backwards at every step. Nobody judged a match by eye. A spot was accepted only if

1. its track over the whole visible arc fits a point on a body turning at constant speed, with a largest deviation below 3.5% of the object's half width, and
2. a second tracking run, backwards from the after photo with other settings, brings the right candidate back to the start and none of the five others.

`verify_spots.py` repeats the check on the shipped marks, in both directions and with three window sizes. It confirms 32 of 32. The right candidate ends within 3.0% of the photo width forwards and 4.6% backwards.

**Candidates.** All six are places the tracker could hold on to in the after photo, so they lie on similar features: rims and gaps of drupelets, seeds, cracks. They were chosen at about the same height above the lower edge as the spot itself. The turn each of them would imply is between 60 and 110 degrees. Rules that ignore the surface do badly: "same height above the lower edge" finds 12 of 32, "closest to the middle of the six" 15, "middle height" 7.

**No help between questions.** An object can appear in more than one question, but the arcs of the turn do not overlap, so no photo lies between the two photos of another question.

## Blind runs

All with Claude Opus 5.6, run as a Claude Code subagent with default effort, on 2026-12-29. Each run got only the instruction and the images, with local Python and a limit of 120 minutes. Web use was forbidden by instruction. The runs were not in an airgapped container.

Both runs worked on a pool of 39 questions with the same instruction. This task is a subset of 32.

| run | time | right in the pool of 39 | right among the 32 kept | reward |
|---|---|---|---|---|
| 1 | 56 min, cut off by a usage limit after a complete answer had been written | 30 | 28 | 0 |
| 2 | 83 min | 29 | 28 | 0 |

A question was kept only if at least one run answered it correctly, so every spot can be found from the photos alone. Five questions that both runs missed were left out for that reason, although the tracks confirm them. Two more were left out because a plain forward track did not hold.

Run 1 missed q24, q25, q26 and q27. Run 2 missed q02, q08, q13 and q21. The task has not been run again as the exact set of 32. `source_map.json` lists both answers for every question.

Earlier versions were easier and were dropped: putting five photos of one turn in order was solved in 38 minutes (21 of 21), and 54 spots with turns of 54 to 88 degrees got 52 right.

## Known limits

The recordings are public. A solver with web access could look up the frames and track the spot itself. The task should be run offline.

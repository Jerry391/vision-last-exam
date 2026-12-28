# Provenance and checks

**Source.** Photographs from the Computational Photography Project for Pill Identification (C3PI) of the U.S. National Library of Medicine, taken from the ePillID release `ePillID_data_v1.0`. `source_map.json` gives the original file and product code of every image. The consumer photos show, according to the NLM challenge notice, the same 1000 pills that were photographed for the reference set.

**Selection.** All round tablets of labeler 00093 that carry only "93" on one side and that have consumer photos: 32 products, 71 photos. Eleven photos that are overexposed, very dark or badly blurred were left out before any blind run.

**Processing.** One channel, the brightest of red, green and blue at each pixel, so that colour does not give the product away. No resizing, no sharpening.

**Ground truth.** The product code that the source data set records for each photo. Nobody judged the match by eye.

**Which queries were kept.** The other 60 photos were each compared with all 32 references by a scoring program that uses only the images:

1. fit the edge of the tablet and turn the digits upright;
2. fit the digits as a groove along a curve lit from an unknown direction, with one shape shared by query and reference, and note the size, spacing and position of the digits relative to the edge;
3. correlate the surface outside the digits (bevel, coating texture, specks) after alignment;
4. add the three scores.

It ranks the right reference first for 49 to 51 of 60 photos, depending on how the scores are weighted. A query is in the task only if the right reference comes first by a margin of at least 0.5 in all six weightings tried. That leaves 42. `scores.csv` lists the margins. The scoring program grew out of the scripts of blind run 1 and has a few hand-set starting values, so it is described here and not shipped.

## Blind runs

All with Claude Opus 5.6, run as a Claude Code subagent with default effort, on 2026-12-28. Each run got only the instruction and the images, with local Python. Web use and pretrained weights were forbidden by instruction. The runs were not in an airgapped container.

| run | queries | time | right | right among the 42 kept | reward |
|---|---|---|---|---|---|
| 1 | 60 | 155 min, no limit given | 59 | 42 | 0 |
| 2 | 59 | 89 min, limit 120 | 43 | 31 | 0 |
| 3 | 42, this task | 74 min, limit 120 | 32 | 32 | **0** |

Run 1 shows that all 42 queries can be answered from the images. It needed more time than this task allows. The one query it missed looked ambiguous on inspection and was removed.

Run 3 missed q07, q17, q18, q27, q28, q29, q31, q32, q36 and q42. The scoring program puts the right reference first for each of them, by 1.6 to 9.9. Six of the ten are three pairs of photos of one product (q07 and q27, q17 and q28, q36 and q42). Each pair got the same wrong answer, a product with nearly the same digits. The model put its own chance of a perfect answer at 2 to 5%.

An easier version with 40 white tablets of several shapes and 24 one-to-one queries was solved in 24 minutes, which is why this version has only round tablets, no colour and repeated products.

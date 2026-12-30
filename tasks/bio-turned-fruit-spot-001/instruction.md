Every question `q01` to `q32` has two photographs of the same single fruit, nut or mushroom: `/workspace/photos/qNN_before.png` and `/workspace/photos/qNN_after.png`.

The object was fixed on the shaft of a motor that turns slowly about a vertical axis. The camera and the lamp never moved. Between the two photos the motor turned by somewhere between 75 and 95 degrees, and the amount varies between questions. On the side facing the camera, the surface moves from right to left in the picture. The background was removed and each photo is cropped to the object, so the two crops are not aligned with each other.

`/workspace/marks.json` gives for every question

- `point`: a spot on the surface in the before photo, as `[x, y]` in pixels from the top left corner, and
- `candidates`: six places `a` to `f` in the after photo, given the same way.

Exactly one candidate is the very same spot of the surface. The other five lie elsewhere on the object at about the same height.

Find the right candidate for every question. Write `/workspace/answer.json`:

```json
{
  "spots": {
    "q01": "<letter>",
    "q02": "<letter>"
  }
}
```

`spots` must have exactly the 32 keys `q01` to `q32`. Every value must be one of the letters `a` to `f`.

The answer scores 1 only if all 32 are right, otherwise 0.

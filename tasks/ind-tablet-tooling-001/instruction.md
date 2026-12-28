`/workspace/references/T01.png` to `/workspace/references/T32.png` are studio photographs of 32 different round tablet products from one manufacturer. Every photo shows the same side of the tablet, the side that carries only the maker's mark "93". Each product is pressed with its own tooling, so the edge bevel, the curve of the face and the exact shape, size, spacing and position of the two digits differ slightly from product to product.

`/workspace/queries/q01.png` to `/workspace/queries/q42.png` were taken with ordinary cameras under everyday light. They show the "93" side of tablets of these products. A product can appear in several queries or in none. A tablet may be rotated or seen at a slight angle, and the light comes from different directions.

All images have been converted to monochrome, and their brightness says nothing about the product. Images are scaled individually, so size in pixels says nothing about the real size of a tablet.

Find the reference product of every query. Write `/workspace/answer.json`:

```json
{
  "matches": {
    "q01": "<reference name>",
    "q02": "<reference name>"
  }
}
```

`matches` must have exactly the 42 keys `q01` to `q42`. Every value must be one of the names `T01` to `T32`.

The answer scores 1 only if all 42 matches are right, otherwise 0.

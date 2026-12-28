Recover the text printed in white letters on the blue side cover of the central sailboat that the camera zooms toward.

- Input video: `/workspace/input.mp4`
- Output file: `/workspace/answer.json`

Write a JSON object to `/workspace/answer.json` with the following exact schema:

```json
{
  "text": "<RECOVERED_TEXT>"
}
```

Example format:

```json
{
  "text": "VOYAGER"
}
```

The score is 1 for an exact match after converting to uppercase and removing whitespace, and 0 otherwise. Punctuation counts.

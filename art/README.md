# Pictures drawn in Blood

Two Blood programs that draw the pictures for this list. They use only Blood's standard library, and work out the 3D shapes, the lighting, the lettering and the PNG files themselves.

## The cover

![awesome blood, with the second word in glossy, dripping red](cover.png)

[src/cover.blood](src/cover.blood) puffs the letters up like balloons, hangs drips from them and lights the result. You need Blood 0.0.28. From this folder:

```sh
blood build src/cover.blood -o cover
./cover cover.png 2560 banner
./cover social-preview.png 1280 social
```

The number is the width. `banner` is the wide README picture, and `social` is the 2:1 one for link previews.

## The blood cells

![A drop made of 246 blood cells: 133 dark, 105 red and 8 gray](blood-cells.png)

A Blood program that draws one blood cell for each open-source project we tried on Blood 0.0.27 on 30 December 2026: 133 failed, 105 compiled (33 of them after `blood pkg update`) and 8 ran out of time. Some of the 133 were already broken before 0.0.27.

To draw it:

```sh
blood build src/bloodcells.blood -o bloodcells
mkdir -p frames
./bloodcells frames 1920 4 240 1 240
```

That writes the finished picture to `frames/00240.png`. The numbers are the width, the smoothing (4 is slow and clean, 2 is quick), the first frame, the step and the last frame.

For the 8-second animation, draw every frame, then join them with [ffmpeg](https://ffmpeg.org):

```sh
./bloodcells frames 1920 2 0 1 239
ffmpeg -framerate 30 -i frames/%05d.png -frames:v 240 -c:v libx264 -crf 16 -pix_fmt yuv420p blood-cells.mp4
```

To show your own numbers, change `PASSED`, `TIMED_OUT` and `TOTAL` at the top of [the program](src/bloodcells.blood), and the words in `frame`.

## Lettering

`glyphs.txt` holds letter shapes from [Inter](https://github.com/rsms/inter), under the [SIL Open Font License](INTER-LICENSE.txt). [make_glyphs.py](make_glyphs.py) made it.

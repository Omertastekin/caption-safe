# caption-safe

Keep burned-in captions readable in vertical video. [Türkçe](README.tr.md)

Captions made by scripts often run off the screen or end up under the app's buttons, because
lines are broken by character count. caption-safe measures text with the font you actually use.

- Counts outline and shadow as part of the width
- At most two lines per caption by default, with balanced line lengths
- Never breaks a word and never shrinks the text; long text becomes several captions
- Prefers to end a caption at the end of a sentence
- Tells you which side of the safe area a caption box crosses

## Install

Python 3.10 or later:

```sh
pip install git+https://github.com/Omertastekin/caption-safe
```

## Fix an SRT file

```sh
caption-safe input.srt -o output.srt --font MyFont.ttf --size 74 --outline 8
```

Use the same font, size and video size when you burn in the captions. An SRT file holds no
position, so set that in your video tool. Inline tags such as `<i>` are removed.

## Use it from Python

```python
from PIL import ImageFont
from caption_safe import SafeArea, split_captions

area = SafeArea(1080, 1920)
font = ImageFont.truetype("MyFont.ttf", 74)

for lines in split_captions("Your long caption text goes here.", font.getlength, area.text_width(outline=8)):
    print(lines)

print(area.check((60, 1400, 1020, 1600)))
# ['left: 60 < 100', 'right: 1020 > 980', 'bottom: 1600 > 1530']
```

## About the default margins

For 1080x1920, the defaults keep 100 px free at each side, 250 px at the top and 390 px at the
bottom. They scale with the video size. They come from making Instagram Reels, are not official
platform values, and apps change their layout. Set your own with
`SafeArea(side=..., top=..., bottom=...)`, as fractions of the frame.

## Limits

- Words are separated by spaces, so languages written without spaces are not supported.
- A single word wider than the safe area is an error. Use a smaller font size.

## Contributing

Bug reports and pull requests are welcome. Run the tests with:

```sh
pip install -e .
python -m unittest discover -s tests
```

## License

MIT

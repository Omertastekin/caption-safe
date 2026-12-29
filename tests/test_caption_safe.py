import tempfile
import unittest
from pathlib import Path

from caption_safe import Cue, SafeArea, distribute_time, format_srt, parse_srt, reflow, split_captions
from caption_safe.cli import main

TURKISH = ("Gökçe yarın sabah erkenden, çocukluk arkadaşıyla birlikte, uzun zamandır ertelediği o önemli "
           "konuşmayı yapacağını söyledi. Şişli'ye gidecekler mi? Çağlayan'dan İğneada'ya...")


def ten(text):
    return len(text) * 10


class SafeAreaTests(unittest.TestCase):
    def test_default_box(self):
        self.assertEqual([round(v) for v in SafeArea().box], [100, 250, 980, 1530])

    def test_scales_with_video(self):
        self.assertEqual([round(v) for v in SafeArea(720, 1280).box], [67, 167, 653, 1020])

    def test_outline_and_shadow_reduce_width(self):
        self.assertAlmostEqual(SafeArea().text_width(outline=8, shadow=2), 860)

    def test_check_reports_each_side(self):
        self.assertEqual(SafeArea().check((100, 250, 980, 1530)), [])
        self.assertEqual(len(SafeArea().check((0, 0, 1080, 1920))), 4)

    def test_custom_bottom_is_respected(self):
        self.assertEqual(SafeArea(bottom=0.1).check((200, 1600, 800, 1700)), [])

    def test_rejects_impossible_margins(self):
        with self.assertRaises(ValueError):
            SafeArea(side=0.5)


class SplitTests(unittest.TestCase):
    def test_keeps_every_word_and_fits(self):
        for width in (150, 200, 333, 880):
            for max_lines in (1, 2, 3):
                captions = split_captions(TURKISH, ten, width, max_lines)
                self.assertEqual(" ".join(line for c in captions for line in c), TURKISH)
                for caption in captions:
                    self.assertLessEqual(len(caption), max_lines)
                    for line in caption:
                        self.assertLessEqual(ten(line), width)

    def test_balances_lines(self):
        self.assertEqual(split_captions("aaaa bbbb cccc dddd", ten, 150), [["aaaa bbbb", "cccc dddd"]])

    def test_ends_at_sentence(self):
        self.assertEqual(split_captions("One two. Three four", ten, 500), [["One two."], ["Three four"]])

    def test_word_too_wide(self):
        with self.assertRaises(ValueError):
            split_captions("extraordinarily", ten, 100)

    def test_empty(self):
        self.assertEqual(split_captions("  ", ten, 100), [])


class SrtTests(unittest.TestCase):
    def test_time_is_shared_without_gaps(self):
        spans = distribute_time([10, 30], 0, 4)
        self.assertEqual(spans, [(0, 1), (1, 4)])

    def test_round_trip(self):
        cues = [Cue(0, 1500, "a\nb"), Cue(3661001, 3662000, "c")]
        self.assertEqual(parse_srt(format_srt(cues)), cues)

    def test_windows_file_with_bom(self):
        self.assertEqual(parse_srt("\ufeff1\r\n00:00:01,000 --> 00:00:02,000\r\nHi\r\n"), [Cue(1000, 2000, "Hi")])

    def test_bad_file(self):
        with self.assertRaises(ValueError):
            parse_srt("not a subtitle")

    def test_reflow_keeps_total_time_and_drops_tags(self):
        new = reflow([Cue(500, 9500, f"<i>{TURKISH}</i>")], ten, 300)
        self.assertEqual((new[0].start, new[-1].end), (500, 9500))
        self.assertTrue(all(a.end == b.start for a, b in zip(new, new[1:])))
        self.assertNotIn("<i>", format_srt(new))


class CliTests(unittest.TestCase):
    def test_real_font(self):
        from PIL import ImageFont
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            font = folder / "font.ttf"
            font.write_bytes(ImageFont.load_default(74).font_bytes)
            (folder / "in.srt").write_text(format_srt([Cue(0, 9000, TURKISH)]), encoding="utf-8")
            args = [str(folder / "in.srt"), "--font", str(font), "--outline", "8"]
            self.assertEqual(main(args + ["-o", str(folder / "out.srt")]), 0)
            self.assertEqual(main(args + ["-o", str(folder / "in.srt")]), 1)
            measure = ImageFont.truetype(str(font), 74).getlength
            lines = [x for c in parse_srt((folder / "out.srt").read_text(encoding="utf-8")) for x in c.text.split("\n")]
            self.assertGreater(len(lines), 2)
            self.assertLessEqual(max(map(measure, lines)), 864)


if __name__ == "__main__":
    unittest.main()

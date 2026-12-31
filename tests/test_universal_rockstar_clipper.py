"""Tests for scripts/universal_rockstar_clipper.py (standard library only).

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import json
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import universal_rockstar_clipper as ac  # noqa: E402


def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


class TimestampTests(unittest.TestCase):
    def test_parse_variants(self):
        self.assertEqual(ac.parse_timestamp(90), 90.0)
        self.assertEqual(ac.parse_timestamp("90.5"), 90.5)
        self.assertEqual(ac.parse_timestamp("01:30"), 90.0)
        self.assertEqual(ac.parse_timestamp("01:01:30.500"), 3690.5)
        self.assertEqual(ac.parse_timestamp("90s"), 90.0)

    def test_parse_rejects_garbage(self):
        with self.assertRaises(ValueError):
            ac.parse_timestamp("soon")

    def test_format_round_trip(self):
        self.assertEqual(ac.format_timestamp(3690.5), "01:01:30.500")
        self.assertEqual(ac.format_timestamp(-5), "00:00:00.000")
        self.assertEqual(ac.format_clock(90), "01:30")
        self.assertEqual(ac.format_clock(3690), "1:01:30")


class TranscriptLoadingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_csv_with_start_end_text(self):
        path = write(self.dir / "t.csv",
                     "start,end,text\n0,4,Hello everyone\n10,14,Wow that was insane!\n")
        cues = ac.load_transcript(path)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[1].start, 10.0)
        self.assertIn("insane", cues[1].text)

    def test_csv_timestamp_only_infers_end(self):
        path = write(self.dir / "t.csv", "timestamp,caption\n00:00,First line\n00:10,Second line\n")
        cues = ac.load_transcript(path)
        self.assertEqual(cues[0].end, 10.0)

    def test_srt(self):
        path = write(self.dir / "t.srt",
                     "1\n00:00:01,000 --> 00:00:04,000\nHello there\n\n"
                     "2\n00:00:10,000 --> 00:00:13,500\nNo way, we won!\n")
        cues = ac.load_transcript(path)
        self.assertEqual([c.start for c in cues], [1.0, 10.0])
        self.assertEqual(cues[1].end, 13.5)

    def test_vtt_strips_tags(self):
        path = write(self.dir / "t.vtt",
                     "WEBVTT\n\n00:01.000 --> 00:04.000\n<c>Hello</c> world\n")
        cues = ac.load_transcript(path)
        self.assertEqual(cues[0].text, "Hello world")

    def test_txt_with_and_without_times(self):
        path = write(self.dir / "t.txt", "[00:05] Timed line\nUntimed line\n")
        cues = ac.load_transcript(path)
        self.assertEqual(cues[0].start, 5.0)
        self.assertGreater(cues[1].start, cues[0].start)

    def test_json_segments(self):
        path = write(self.dir / "t.json", json.dumps(
            {"segments": [{"start": 0, "end": 3, "text": "Hi"},
                          {"start": 5, "duration": 2, "text": "There"}]}))
        cues = ac.load_transcript(path)
        self.assertEqual(cues[1].end, 7.0)

    def test_empty_transcript_raises(self):
        path = write(self.dir / "t.csv", "start,end,text\n")
        with self.assertRaises(ValueError):
            ac.load_transcript(path)


class EnergyLoadingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_energy_csv_flexible_headers(self):
        path = write(self.dir / "e.csv", "time,rms\n0,0.1\n1,0.9\n2,0.2\n")
        points = ac.load_energy_csv(path)
        self.assertEqual([p.energy for p in points], [0.1, 0.9, 0.2])

    def test_wav_energy_finds_loud_second(self):
        path = self.dir / "a.wav"
        rate = 8000
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            quiet = struct.pack("<h", 100) * rate
            loud = struct.pack("<h", 20000) * rate
            wav.writeframes(quiet + loud + quiet)
        points = ac.load_wav_energy(path, window=1.0)
        self.assertEqual(len(points), 3)
        loudest = max(points, key=lambda p: p.energy)
        self.assertAlmostEqual(loudest.time, 1.5, places=1)
        self.assertGreater(points[1].energy, points[0].energy * 5)


class ScoringTests(unittest.TestCase):
    def test_excited_cue_scores_above_plain_cue(self):
        plain, _ = ac.score_cue(ac.Cue(0, 4, "We are walking to the next room now"))
        excited, reasons = ac.score_cue(
            ac.Cue(10, 14, "Wow, no way! That clutch play was insane!"))
        self.assertGreater(excited, plain)
        self.assertTrue(any("excitement" in r for r in reasons))

    def test_energy_peak_scores_above_quiet(self):
        points = [ac.EnergyPoint(t, 0.1) for t in range(10)]
        points[5] = ac.EnergyPoint(5, 1.0)
        scores = ac.score_energy(points)
        self.assertEqual(max(range(len(scores)), key=lambda i: scores[i]), 5)
        self.assertGreater(scores[5], scores[0])

    def test_find_highlights_merges_agreeing_sources(self):
        cues = [ac.Cue(0, 4, "A calm introduction to the session today"),
                ac.Cue(100, 104, "Wow, incredible! We finally won the final!")]
        energy = [ac.EnergyPoint(t, 0.1) for t in range(0, 200, 5)]
        energy.append(ac.EnergyPoint(102, 1.0))
        highlights = ac.find_highlights(cues, energy, top_n=5, min_gap=8)
        self.assertTrue(highlights)
        top = highlights[0]
        self.assertAlmostEqual(top.time, 102, delta=3)
        self.assertEqual(set(top.sources), {"transcript", "audio"})

    def test_find_highlights_requires_input(self):
        with self.assertRaises(ValueError):
            ac.find_highlights()

    def test_highlights_respect_min_gap(self):
        cues = [ac.Cue(t, t + 3, "Wow amazing incredible moment!")
                for t in (0, 3, 6, 100, 103)]
        highlights = ac.find_highlights(cues, top_n=10, min_gap=20)
        times = sorted(h.time for h in highlights)
        for earlier, later in zip(times, times[1:]):
            self.assertGreaterEqual(later - earlier, 20)


class PlanningTests(unittest.TestCase):
    def _fixture(self):
        cues = []
        for t in range(0, 600, 10):
            text = "Regular discussion continues here for a while"
            if t in (200, 450):
                text = "Wow, unbelievable! That was the winning moment, finally!"
            cues.append(ac.Cue(t, t + 8, text))
        highlights = ac.find_highlights(cues, top_n=10, min_gap=30)
        return cues, highlights

    def test_plan_clips_shape(self):
        cues, highlights = self._fixture()
        clips = ac.plan_clips(highlights, cues=cues, count=2,
                              target_duration=40, source_duration=600)
        self.assertEqual(len(clips), 2)
        for clip in clips:
            self.assertGreaterEqual(clip.duration, 15)
            self.assertLessEqual(clip.duration, 60)
            self.assertTrue(clip.hook)
            self.assertTrue(clip.caption)
            self.assertTrue(clip.title_options)
            self.assertGreaterEqual(clip.start, 0)
            self.assertLessEqual(clip.end, 600)
        # Chronological and non-overlapping.
        self.assertLess(clips[0].start, clips[1].start)
        self.assertLessEqual(clips[0].end, clips[1].start)
        self.assertEqual({c.rank for c in clips}, {1, 2})

    def test_plan_validates_durations(self):
        _, highlights = self._fixture()
        with self.assertRaises(ValueError):
            ac.plan_clips(highlights, target_duration=90, max_duration=60)

    def test_plan_without_transcript_still_has_hook(self):
        highlights = [ac.Highlight(time=100, start=98, end=102, score=5.0,
                                   reasons=["audio energy peak"])]
        clips = ac.plan_clips(highlights, count=1)
        self.assertTrue(clips[0].hook)
        self.assertEqual(clips[0].transcript_excerpt, "")

    def test_exports_contain_rights_reminder(self):
        cues, highlights = self._fixture()
        clips = ac.plan_clips(highlights, cues=cues, count=1)
        payload = ac.plan_to_dict(clips, source="stream.mp4")
        self.assertIn("rights", payload["rights_reminder"].lower())
        self.assertEqual(payload["aspect_ratio"], "9:16")
        self.assertIn("start_timecode", payload["clips"][0])
        markdown = ac.render_plan_markdown(clips, source="stream.mp4")
        self.assertIn("# Clip plan", markdown)
        self.assertIn("Rights check", markdown)
        self.assertIn(clips[0].hook, markdown)


class FfmpegTests(unittest.TestCase):
    def _clip(self):
        return ac.Clip(id="clip-01", rank=1, start=10.0, end=55.0,
                       duration=45.0, peak_time=25.0, score=5.0,
                       hook="Hook", caption="Caption.", title_options=["Hook"],
                       hashtags=[], reasons=[], transcript_excerpt="")

    def test_each_style_is_1080x1920(self):
        for style in ("blur", "crop", "fit"):
            [command] = ac.ffmpeg_commands([self._clip()], "in.mp4", style=style)
            self.assertIn("1080:1920", command)
            self.assertIn("-ss 10.000", command)
            self.assertIn("clip-01.mp4", command)

    def test_source_path_with_spaces_is_quoted(self):
        [command] = ac.ffmpeg_commands([self._clip()], "my stream.mp4")
        self.assertIn("'my stream.mp4'", command)

    def test_subtitles_are_burned_when_given(self):
        [command] = ac.ffmpeg_commands([self._clip()], "in.mp4",
                                       subtitles="caps.srt")
        self.assertIn("subtitles=", command)

    def test_unknown_style_raises(self):
        with self.assertRaises(ValueError):
            ac.ffmpeg_commands([self._clip()], "in.mp4", style="stretch")


class CliTests(unittest.TestCase):
    def test_plan_then_ffmpeg_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            transcript = write(
                base / "t.csv",
                "start,end,text\n"
                "0,8,Welcome back to the show everyone today\n"
                "100,108,Wow no way that was an incredible winning moment!\n"
                "300,308,Thanks for watching and see you next time\n",
            )
            energy = write(base / "e.csv",
                           "time,energy\n0,0.1\n50,0.1\n104,1.0\n200,0.1\n")
            plan_json = base / "out" / "plan.json"
            plan_md = base / "out" / "plan.md"
            rc = ac.main([
                "plan", "--transcript", str(transcript),
                "--energy", str(energy), "--count", "1",
                "--source", "stream.mp4", "--source-duration", "400",
                "--out", str(plan_json), "--md", str(plan_md),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(plan_json.read_text(encoding="utf-8"))
            self.assertEqual(len(data["clips"]), 1)
            self.assertIn("Clip plan", plan_md.read_text(encoding="utf-8"))

            script = base / "render.sh"
            rc = ac.main([
                "ffmpeg", "--plan", str(plan_json), "--source", "stream.mp4",
                "--out", str(script),
            ])
            self.assertEqual(rc, 0)
            self.assertIn("ffmpeg", script.read_text(encoding="utf-8"))

    def test_analyze_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            energy = write(base / "e.csv", "time,energy\n0,0.1\n10,1.0\n20,0.1\n")
            out = base / "highlights.json"
            rc = ac.main(["analyze", "--energy", str(energy), "--out", str(out)])
            self.assertEqual(rc, 0)
            self.assertTrue(json.loads(out.read_text())["highlights"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Universal Rockstar Clipper: find highlight moments and plan short vertical clips.

Original, standard-library-only tooling for any AI agent (or human) working
with any stream, podcast, match, lesson, talk, or other long video.

What this tool does:
  * reads a transcript (CSV / SRT / VTT / TXT / JSON), an audio-energy CSV,
    and/or a PCM WAV file;
  * scores moments for excitement, emotion, laughter, emphasis, and loudness;
  * plans non-overlapping clips with a hook, caption, and title options;
  * exports the plan as JSON and/or Markdown;
  * generates 9:16 ffmpeg commands (it never runs ffmpeg itself).

What this tool does not do:
  * download video, bypass access controls, or fetch other people's content;
  * decide whether you have the rights to clip something. Only clip material
    you own, have permission for, or that a campaign / licence explicitly
    allows, and follow that campaign's rules exactly;
  * promise views, virality, or earnings. Scores are heuristics, not results.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import shlex
import struct
import sys
import wave
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Optional, Sequence

__version__ = "1.0.0"

# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------


@dataclass
class Cue:
    """One transcript segment."""

    start: float
    end: float
    text: str


@dataclass
class EnergyPoint:
    """Audio energy (RMS, volume, dB, ...) at a point in time."""

    time: float
    energy: float


@dataclass
class Highlight:
    """A scored candidate moment."""

    time: float
    start: float
    end: float
    score: float
    reasons: list[str] = field(default_factory=list)
    text: str = ""
    sources: list[str] = field(default_factory=list)


@dataclass
class Clip:
    """A planned clip ready for human review and editing."""

    id: str
    rank: int
    start: float
    end: float
    duration: float
    peak_time: float
    score: float
    hook: str
    caption: str
    title_options: list[str]
    hashtags: list[str]
    reasons: list[str]
    transcript_excerpt: str


# ---------------------------------------------------------------------------
# Timestamps
# ---------------------------------------------------------------------------

_TIMESTAMP_RE = re.compile(
    r"^\s*(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?\s*$"
)


def parse_timestamp(value: object) -> float:
    """Parse seconds, ``MM:SS``, ``HH:MM:SS.mmm`` or ``90s`` into seconds."""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        raise ValueError("empty timestamp")
    if text.lower().endswith("s"):
        return float(text[:-1])
    try:
        return float(text)
    except ValueError:
        pass
    match = _TIMESTAMP_RE.match(text)
    if not match:
        raise ValueError(f"unrecognised timestamp: {value!r}")
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2))
    seconds = int(match.group(3))
    millis = int((match.group(4) or "0").ljust(3, "0"))
    return hours * 3600 + minutes * 60 + seconds + millis / 1000.0


def format_timestamp(seconds: float) -> str:
    """Format seconds as ``HH:MM:SS.mmm`` (never negative)."""
    total_ms = int(round(max(0.0, seconds) * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def format_clock(seconds: float) -> str:
    """Format seconds as ``MM:SS`` (or ``H:MM:SS`` past an hour)."""
    total = int(round(max(0.0, seconds)))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


# ---------------------------------------------------------------------------
# Loading transcripts
# ---------------------------------------------------------------------------

_START_KEYS = ("start", "start_time", "timestamp", "time", "begin", "from")
_END_KEYS = ("end", "end_time", "finish", "to")
_TEXT_KEYS = ("text", "caption", "transcript", "content", "line")


def _pick(row: dict, keys: Sequence[str]) -> Optional[object]:
    lowered = {str(k).strip().lower(): v for k, v in row.items() if k is not None}
    for key in keys:
        if key in lowered and str(lowered[key]).strip() != "":
            return lowered[key]
    return None


def _finalise_cues(cues: list[Cue]) -> list[Cue]:
    cues = [c for c in cues if c.text.strip()]
    cues.sort(key=lambda c: c.start)
    for i, cue in enumerate(cues):
        if cue.end <= cue.start:
            nxt = cues[i + 1].start if i + 1 < len(cues) else cue.start + 4.0
            cue.end = max(cue.start + 0.5, nxt)
        cue.text = " ".join(cue.text.split())
    return cues


def _load_transcript_csv(path: Path) -> list[Cue]:
    cues: list[Cue] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: CSV has no header row")
        for row in reader:
            start_raw = _pick(row, _START_KEYS)
            text_raw = _pick(row, _TEXT_KEYS)
            if start_raw is None or text_raw is None:
                continue
            start = parse_timestamp(start_raw)
            end_raw = _pick(row, _END_KEYS)
            end = parse_timestamp(end_raw) if end_raw is not None else start
            cues.append(Cue(start=start, end=end, text=str(text_raw)))
    return _finalise_cues(cues)


def _load_transcript_json(path: Path) -> list[Cue]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        for key in ("segments", "cues", "transcript", "items"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            data = [data]
    cues: list[Cue] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        start_raw = _pick(item, _START_KEYS)
        text_raw = _pick(item, _TEXT_KEYS)
        if start_raw is None or text_raw is None:
            continue
        start = parse_timestamp(start_raw)
        end_raw = _pick(item, _END_KEYS)
        duration = item.get("duration")
        if end_raw is not None:
            end = parse_timestamp(end_raw)
        elif duration is not None:
            end = start + float(duration)
        else:
            end = start
        cues.append(Cue(start=start, end=end, text=str(text_raw)))
    return _finalise_cues(cues)


_ARROW_RE = re.compile(
    r"(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})"
    r"\s*-->\s*"
    r"(\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})"
)
_TAG_RE = re.compile(r"<[^>]+>")


def _load_transcript_subtitles(path: Path) -> list[Cue]:
    """Parse SRT or WebVTT."""
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig"))
    for block in blocks:
        match = _ARROW_RE.search(block)
        if not match:
            continue
        lines = [
            line.strip()
            for line in block[match.end():].splitlines()
            if line.strip()
        ]
        text = _TAG_RE.sub("", " ".join(lines)).strip()
        if text:
            cues.append(
                Cue(
                    start=parse_timestamp(match.group(1)),
                    end=parse_timestamp(match.group(2)),
                    text=text,
                )
            )
    return _finalise_cues(cues)


_TXT_TIME_RE = re.compile(
    r"^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?)\]?\s*[-–—:]?\s+(.*)$"
)


def _load_transcript_txt(path: Path) -> list[Cue]:
    cues: list[Cue] = []
    cursor = 0.0
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line:
            continue
        match = _TXT_TIME_RE.match(line)
        if match:
            start = parse_timestamp(match.group(1))
            text = match.group(2).strip()
        else:
            start = cursor
            text = line
        cues.append(Cue(start=start, end=start + 4.0, text=text))
        cursor = start + 4.0
    return _finalise_cues(cues)


def load_transcript(path: str | Path) -> list[Cue]:
    """Load a transcript from CSV, SRT, VTT, TXT, or JSON."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".csv":
        cues = _load_transcript_csv(p)
    elif suffix == ".json":
        cues = _load_transcript_json(p)
    elif suffix in (".srt", ".vtt"):
        cues = _load_transcript_subtitles(p)
    elif suffix in (".txt", ".md", ""):
        cues = _load_transcript_txt(p)
    else:
        raise ValueError(
            f"unsupported transcript type {suffix!r}; use .csv, .srt, .vtt, .txt, or .json"
        )
    if not cues:
        raise ValueError(f"{p}: no transcript cues found")
    return cues


# ---------------------------------------------------------------------------
# Loading audio energy
# ---------------------------------------------------------------------------

_ENERGY_KEYS = ("energy", "rms", "volume", "loudness", "db", "level", "amplitude")


def load_energy_csv(path: str | Path) -> list[EnergyPoint]:
    """Load a ``time,energy`` style CSV (header names are flexible)."""
    p = Path(path)
    points: list[EnergyPoint] = []
    with p.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{p}: CSV has no header row")
        for row in reader:
            time_raw = _pick(row, _START_KEYS)
            energy_raw = _pick(row, _ENERGY_KEYS)
            if time_raw is None or energy_raw is None:
                continue
            points.append(
                EnergyPoint(
                    time=parse_timestamp(time_raw),
                    energy=float(str(energy_raw).strip()),
                )
            )
    points.sort(key=lambda pt: pt.time)
    if not points:
        raise ValueError(f"{p}: no energy rows found")
    return points


def load_wav_energy(path: str | Path, window: float = 1.0) -> list[EnergyPoint]:
    """Compute per-window RMS energy (0.0–1.0) from a PCM WAV file."""
    if window <= 0:
        raise ValueError("window must be positive")
    with wave.open(str(path), "rb") as wav:
        if wav.getcomptype() != "NONE":
            raise ValueError("only uncompressed PCM WAV files are supported")
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        total_frames = wav.getnframes()
        frames_per_window = max(1, int(round(rate * window)))
        full_scale = float(1 << (8 * width - 1))
        points: list[EnergyPoint] = []
        frame_index = 0
        while frame_index < total_frames:
            chunk = wav.readframes(frames_per_window)
            if not chunk:
                break
            samples = _decode_pcm(chunk, width)
            if samples:
                rms = math.sqrt(sum(s * s for s in samples) / len(samples))
                points.append(
                    EnergyPoint(
                        time=(frame_index + frames_per_window / 2) / rate,
                        energy=min(1.0, rms / full_scale),
                    )
                )
            frame_index += frames_per_window
            _ = channels  # samples already include every channel
    if not points:
        raise ValueError(f"{path}: WAV file contains no audio frames")
    return points


def _decode_pcm(chunk: bytes, width: int) -> list[float]:
    if width == 1:  # unsigned 8-bit
        return [b - 128 for b in chunk]
    if width == 2:
        count = len(chunk) // 2
        return list(struct.unpack(f"<{count}h", chunk[: count * 2]))
    if width == 3:
        values: list[float] = []
        for i in range(0, len(chunk) - 2, 3):
            values.append(
                int.from_bytes(chunk[i : i + 3], "little", signed=True)
            )
        return values
    if width == 4:
        count = len(chunk) // 4
        return list(struct.unpack(f"<{count}i", chunk[: count * 4]))
    raise ValueError(f"unsupported WAV sample width: {width} bytes")


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

# Generic, cross-topic signal words. Deliberately not tied to one game,
# show, sport, or creator.
_SIGNAL_GROUPS: dict[str, tuple[float, tuple[str, ...]]] = {
    "excitement": (
        2.0,
        (
            "wow", "insane", "incredible", "unbelievable", "amazing",
            "clutch", "finally", "no way", "oh my god", "omg", "epic",
            "perfect", "record", "first time", "never seen", "let's go",
            "lets go", "come on", "yes!", "winner", "champion",
            "breakthrough", "game changer", "mind blown", "shocked",
        ),
    ),
    "payoff": (
        1.6,
        (
            "goal", "touchdown", "knockout", "victory", "won", "win",
            "solved", "answer", "result", "revealed", "secret",
            "announced", "launched", "million", "billion",
        ),
    ),
    "emotion": (
        1.2,
        (
            "love", "hate", "scared", "surprised", "angry", "happy",
            "sad", "crying", "proud", "afraid", "nervous", "excited",
            "heartbreaking", "beautiful",
        ),
    ),
    "laughter": (1.4, ("haha", "hahaha", "lol", "laughing", "funny", "joke")),
    "insight": (
        1.1,
        (
            "important", "remember", "warning", "mistake", "lesson",
            "how to", "here's why", "heres why", "the truth", "actually",
            "instead", "key point", "rule", "strategy", "tip",
        ),
    ),
    "tension": (
        1.3,
        (
            "wait", "oh no", "danger", "risk", "problem", "failed",
            "crash", "close call", "last second", "overtime", "tie",
            "pressure", "deadline",
        ),
    ),
}

_NUMBER_RE = re.compile(r"(\$|£|€)?\d[\d,.]*\s*(%|k|m|million|billion)?", re.I)


def score_cue(cue: Cue) -> tuple[float, list[str]]:
    """Score one transcript cue; returns ``(score, reasons)``."""
    text = cue.text
    lowered = f" {text.lower()} "
    score = 0.0
    reasons: list[str] = []

    for label, (weight, phrases) in _SIGNAL_GROUPS.items():
        hits = [p for p in phrases if p in lowered]
        if hits:
            score += weight + 0.4 * (len(hits) - 1)
            reasons.append(f"{label}: {', '.join(hits[:3])}")

    exclamations = text.count("!")
    if exclamations:
        score += min(1.5, 0.6 * exclamations)
        reasons.append("exclamation / raised energy in delivery")

    if "?" in text:
        score += 0.5
        reasons.append("question that invites an answer")

    letters = [c for c in text if c.isalpha()]
    if letters:
        caps_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
        if caps_ratio > 0.5 and len(letters) >= 4:
            score += 1.0
            reasons.append("shouted / emphasised words (capitals)")

    if _NUMBER_RE.search(text):
        score += 0.4
        reasons.append("specific number or amount")

    words = text.split()
    if 4 <= len(words) <= 22:
        score += 0.3
    elif len(words) < 3:
        score -= 0.5
        reasons.append("very short cue (weak on its own)")

    return round(max(0.0, score), 3), reasons


def _smooth(values: Sequence[float], radius: int = 1) -> list[float]:
    out: list[float] = []
    for i in range(len(values)):
        window = values[max(0, i - radius) : i + radius + 1]
        out.append(sum(window) / len(window))
    return out


def score_energy(points: Sequence[EnergyPoint]) -> list[float]:
    """Score each energy point 0–~6 using smoothed loudness vs. the median."""
    if not points:
        return []
    raw = [pt.energy for pt in points]
    # Mostly the raw value (so the true peak wins) with a little smoothing
    # (so one-sample noise does not dominate).
    smoothed = [
        0.7 * value + 0.3 * neighbour
        for value, neighbour in zip(raw, _smooth(raw, radius=1))
    ]
    ordered = sorted(smoothed)
    median = ordered[len(ordered) // 2]
    spread = ordered[int(0.9 * (len(ordered) - 1))] - median
    if spread <= 0:
        spread = max(ordered) - median or 1.0
    scores: list[float] = []
    for value in smoothed:
        # 0 at the median, ~3 at the 90th percentile, capped at 6.
        scores.append(round(max(0.0, min(6.0, 3.0 * (value - median) / spread)), 3))
    return scores


def find_highlights(
    cues: Optional[Sequence[Cue]] = None,
    energy: Optional[Sequence[EnergyPoint]] = None,
    top_n: int = 10,
    min_gap: float = 8.0,
) -> list[Highlight]:
    """Find highlight moments from transcript and/or audio energy.

    Candidates from both sources that fall within ``min_gap`` seconds are
    merged (agreement between words and loudness is a strong signal).
    Results are sorted by score, highest first, and are at least
    ``min_gap`` seconds apart.
    """
    if not cues and not energy:
        raise ValueError("provide a transcript, an energy CSV, or a WAV file")
    if top_n <= 0:
        raise ValueError("top_n must be positive")

    candidates: list[Highlight] = []

    if cues:
        for cue in cues:
            score, reasons = score_cue(cue)
            if score >= 1.0:
                candidates.append(
                    Highlight(
                        time=(cue.start + cue.end) / 2,
                        start=cue.start,
                        end=cue.end,
                        score=score,
                        reasons=reasons,
                        text=cue.text,
                        sources=["transcript"],
                    )
                )

    if energy:
        scores = score_energy(energy)
        for point, score in zip(energy, scores):
            if score >= 1.5:
                candidates.append(
                    Highlight(
                        time=point.time,
                        start=max(0.0, point.time - 2.0),
                        end=point.time + 2.0,
                        score=score,
                        reasons=[f"audio energy peak (score {score:.1f})"],
                        sources=["audio"],
                    )
                )

    if not candidates:
        # Fall back to the single loudest / longest moment rather than
        # returning nothing, and say so honestly in the reason.
        if energy:
            loudest = max(energy, key=lambda pt: pt.energy)
            candidates.append(
                Highlight(
                    time=loudest.time,
                    start=max(0.0, loudest.time - 2.0),
                    end=loudest.time + 2.0,
                    score=0.5,
                    reasons=["loudest moment (no strong signal found; review manually)"],
                    sources=["audio"],
                )
            )
        elif cues:
            longest = max(cues, key=lambda c: len(c.text))
            candidates.append(
                Highlight(
                    time=(longest.start + longest.end) / 2,
                    start=longest.start,
                    end=longest.end,
                    score=0.5,
                    reasons=["longest cue (no strong signal found; review manually)"],
                    text=longest.text,
                    sources=["transcript"],
                )
            )

    # Merge nearby candidates, strongest first.
    candidates.sort(key=lambda h: h.score, reverse=True)
    merged: list[Highlight] = []
    for cand in candidates:
        neighbour = next(
            (m for m in merged if abs(m.time - cand.time) < min_gap), None
        )
        if neighbour is None:
            merged.append(cand)
        else:
            both = set(neighbour.sources) | set(cand.sources)
            neighbour.score = round(
                neighbour.score + 0.5 * cand.score
                + (1.0 if len(both) > 1 else 0.0),
                3,
            )
            neighbour.start = min(neighbour.start, cand.start)
            neighbour.end = max(neighbour.end, cand.end)
            neighbour.sources = sorted(both)
            for reason in cand.reasons:
                if reason not in neighbour.reasons:
                    neighbour.reasons.append(reason)
            if not neighbour.text and cand.text:
                neighbour.text = cand.text

    merged.sort(key=lambda h: h.score, reverse=True)
    return merged[:top_n]


# ---------------------------------------------------------------------------
# Clip planning
# ---------------------------------------------------------------------------

_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "so", "to", "of",
    "in", "on", "at", "for", "with", "is", "are", "was", "were", "it",
    "this", "that", "i", "you", "we", "they", "he", "she", "my", "your",
    "me", "just", "really", "very", "like", "oh", "yeah", "okay", "ok",
    "gonna", "got", "get", "one", "all", "out", "up", "do", "did",
}


def _clean_hook(text: str, limit: int = 90) -> str:
    hook = " ".join(text.split()).strip(" -–—")
    if len(hook) > limit:
        hook = hook[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    if hook and hook[0].islower():
        hook = hook[0].upper() + hook[1:]
    return hook


def _hashtags(text: str, limit: int = 5) -> list[str]:
    counts: dict[str, int] = {}
    for word in re.findall(r"[A-Za-z][A-Za-z0-9']{2,}", text):
        key = word.lower().strip("'")
        if key not in _STOPWORDS:
            counts[key] = counts.get(key, 0) + 1
    ranked = sorted(counts, key=lambda k: (-counts[k], k))
    tags = ["#" + re.sub(r"[^A-Za-z0-9]", "", w) for w in ranked[:limit]]
    return [t for t in tags if len(t) > 2]


def _snap(value: float, boundaries: Iterable[float], tolerance: float = 4.0) -> float:
    nearest = min(boundaries, key=lambda b: abs(b - value), default=None)
    if nearest is not None and abs(nearest - value) <= tolerance:
        return nearest
    return value


def plan_clips(
    highlights: Sequence[Highlight],
    cues: Optional[Sequence[Cue]] = None,
    count: int = 5,
    target_duration: float = 45.0,
    min_duration: float = 15.0,
    max_duration: float = 60.0,
    source_duration: Optional[float] = None,
) -> list[Clip]:
    """Turn highlights into non-overlapping clip plans with hooks/captions.

    The peak sits about a third into each clip so there is setup before the
    payoff and a short tail after it. Boundaries snap to nearby transcript
    cue edges so clips do not start or end mid-sentence when avoidable.
    """
    if count <= 0:
        raise ValueError("count must be positive")
    if not (0 < min_duration <= target_duration <= max_duration):
        raise ValueError(
            "durations must satisfy 0 < min <= target <= max "
            f"(got min={min_duration}, target={target_duration}, max={max_duration})"
        )

    cue_starts = [c.start for c in cues] if cues else []
    cue_ends = [c.end for c in cues] if cues else []
    selected: list[tuple[Highlight, float, float]] = []

    for highlight in sorted(highlights, key=lambda h: h.score, reverse=True):
        if len(selected) >= count:
            break
        start = highlight.time - target_duration * 0.35
        end = start + target_duration
        if start < 0:
            end -= start
            start = 0.0
        if source_duration is not None and end > source_duration:
            start = max(0.0, start - (end - source_duration))
            end = source_duration
        if cue_starts:
            snapped_start = _snap(start, cue_starts)
            snapped_end = _snap(end, cue_ends)
            if min_duration <= snapped_end - snapped_start <= max_duration:
                start, end = snapped_start, snapped_end
        if end - start < min_duration:
            end = start + min_duration
            if source_duration is not None:
                end = min(end, source_duration)
                start = max(0.0, end - min_duration)
        if any(start < e and s < end for _, s, e in selected):
            continue  # overlaps an already-selected, stronger clip
        selected.append((highlight, round(start, 3), round(end, 3)))

    selected.sort(key=lambda item: item[1])  # chronological for editing
    ranked = sorted(selected, key=lambda item: item[0].score, reverse=True)
    rank_of = {id(item[0]): i + 1 for i, item in enumerate(ranked)}

    clips: list[Clip] = []
    for index, (highlight, start, end) in enumerate(selected, start=1):
        window_cues = (
            [c for c in cues if c.end > start and c.start < end] if cues else []
        )
        excerpt = " ".join(c.text for c in window_cues).strip()
        if window_cues:
            strongest = max(window_cues, key=lambda c: score_cue(c)[0])
            hook = _clean_hook(strongest.text)
        elif highlight.text:
            hook = _clean_hook(highlight.text)
        else:
            hook = "Watch this moment build to its payoff"
        caption_seed = excerpt or highlight.text or hook
        caption = _clean_hook(caption_seed, limit=180)
        if caption and not caption.endswith((".", "!", "?", "…")):
            caption += "."
        titles = [
            hook,
            f"{format_clock(highlight.time)} — {hook}" if hook else hook,
            f"The moment everyone will replay: {hook}",
        ]
        # De-duplicate while preserving order; never invent claims about
        # people or events that are not in the transcript.
        titles = list(dict.fromkeys(t for t in titles if t))
        clips.append(
            Clip(
                id=f"clip-{index:02d}",
                rank=rank_of[id(highlight)],
                start=start,
                end=end,
                duration=round(end - start, 3),
                peak_time=round(highlight.time, 3),
                score=highlight.score,
                hook=hook,
                caption=caption,
                title_options=titles,
                hashtags=_hashtags(excerpt or hook),
                reasons=list(highlight.reasons),
                transcript_excerpt=excerpt[:600],
            )
        )
    return clips


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

RIGHTS_REMINDER = (
    "Rights check before publishing: only post clips you own, have written "
    "permission for, or that a campaign/licence explicitly allows — and then "
    "follow that campaign's rules (platform, tags, disclosures, minimums, "
    "no reposting/botting) exactly. Scores here are heuristics; no views or "
    "earnings are guaranteed."
)


def plan_to_dict(clips: Sequence[Clip], source: Optional[str] = None) -> dict:
    return {
        "tool": "universal-rockstar-clipper",
        "version": __version__,
        "source": source,
        "aspect_ratio": "9:16",
        "rights_reminder": RIGHTS_REMINDER,
        "clips": [
            {
                **asdict(clip),
                "start_timecode": format_timestamp(clip.start),
                "end_timecode": format_timestamp(clip.end),
                "peak_timecode": format_timestamp(clip.peak_time),
            }
            for clip in clips
        ],
    }


def render_plan_markdown(clips: Sequence[Clip], source: Optional[str] = None) -> str:
    lines = [
        "# Clip plan",
        "",
        f"- Source: {source or '(not specified)'}",
        "- Format: 9:16 vertical",
        f"- Clips: {len(clips)}",
        "",
        f"> {RIGHTS_REMINDER}",
        "",
    ]
    for clip in clips:
        lines += [
            f"## {clip.id} (rank {clip.rank}, score {clip.score:.1f})",
            "",
            f"- Range: {format_timestamp(clip.start)} → {format_timestamp(clip.end)}"
            f" ({clip.duration:.1f}s, peak at {format_timestamp(clip.peak_time)})",
            f"- Hook (first 2 seconds / on-screen text): {clip.hook}",
            f"- Caption: {clip.caption}",
            "- Title options:",
        ]
        lines += [f"  - {title}" for title in clip.title_options]
        if clip.hashtags:
            lines.append(f"- Hashtag ideas (review before use): {' '.join(clip.hashtags)}")
        if clip.reasons:
            lines.append(f"- Why this moment: {'; '.join(clip.reasons)}")
        if clip.transcript_excerpt:
            lines += ["", f"> {clip.transcript_excerpt}", ""]
        lines += [
            "- Review: [ ] rights/permission confirmed  [ ] hook is accurate, "
            "not misleading  [ ] captions checked  [ ] campaign tags/disclosure added",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def _write_text(path: str | Path, content: str) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# ffmpeg command generation (commands are printed/written, never executed)
# ---------------------------------------------------------------------------

_FILTERS = {
    # Blurred-background fill: keeps the whole frame visible, fills 9:16.
    "blur": (
        "[0:v]split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,boxblur=20:5[bgblur];"
        "[fg]scale=1080:-2[fgscaled];"
        "[bgblur][fgscaled]overlay=(W-w)/2:(H-h)/2,setsar=1[vout]"
    ),
    # Centre crop: fills the frame, may cut off sides — check faces/HUD.
    "crop": (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,setsar=1[vout]"
    ),
    # Fit with black bars: nothing cropped, bars top/bottom.
    "fit": (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1[vout]"
    ),
}


def _escape_subtitle_path(path: str) -> str:
    return path.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def ffmpeg_commands(
    clips: Sequence[Clip],
    source: str,
    outdir: str = "clips",
    style: str = "blur",
    subtitles: Optional[str] = None,
    crf: int = 18,
    preset: str = "medium",
) -> list[str]:
    """Build one 9:16 (1080×1920) ffmpeg command per clip.

    ``subtitles``, if given, must be a subtitle file whose timestamps are
    relative to each clip's start (export per-clip captions from your
    editor); it is burned in with a readable default style.
    """
    if style not in _FILTERS:
        raise ValueError(f"style must be one of {sorted(_FILTERS)}, got {style!r}")
    commands: list[str] = []
    for clip in clips:
        graph = _FILTERS[style]
        if subtitles:
            graph = graph.replace(
                "[vout]",
                "[vbase];[vbase]subtitles="
                f"'{_escape_subtitle_path(subtitles)}'"
                ":force_style='FontSize=18,Outline=2,Alignment=2,MarginV=60'[vout]",
            )
        output = str(Path(outdir) / f"{clip.id}.mp4")
        argv = [
            "ffmpeg", "-hide_banner", "-y",
            "-ss", f"{clip.start:.3f}",
            "-i", source,
            "-t", f"{clip.duration:.3f}",
            "-filter_complex", graph,
            "-map", "[vout]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            output,
        ]
        commands.append(shlex.join(argv))
    return commands


def clips_from_plan_dict(data: dict) -> list[Clip]:
    clips: list[Clip] = []
    for item in data.get("clips", []):
        clips.append(
            Clip(
                id=item["id"],
                rank=int(item.get("rank", 0)),
                start=float(item["start"]),
                end=float(item["end"]),
                duration=float(item.get("duration", item["end"] - item["start"])),
                peak_time=float(item.get("peak_time", item["start"])),
                score=float(item.get("score", 0)),
                hook=item.get("hook", ""),
                caption=item.get("caption", ""),
                title_options=list(item.get("title_options", [])),
                hashtags=list(item.get("hashtags", [])),
                reasons=list(item.get("reasons", [])),
                transcript_excerpt=item.get("transcript_excerpt", ""),
            )
        )
    if not clips:
        raise ValueError("plan contains no clips")
    return clips


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _load_inputs(args: argparse.Namespace) -> tuple[Optional[list[Cue]], Optional[list[EnergyPoint]]]:
    cues = load_transcript(args.transcript) if getattr(args, "transcript", None) else None
    energy: Optional[list[EnergyPoint]] = None
    if getattr(args, "energy", None):
        energy = load_energy_csv(args.energy)
    if getattr(args, "wav", None):
        wav_points = load_wav_energy(args.wav, window=args.wav_window)
        energy = (energy or []) + wav_points
        energy.sort(key=lambda pt: pt.time)
    if cues is None and not energy:
        raise SystemExit(
            "error: provide at least one of --transcript, --energy, or --wav"
        )
    return cues, energy


def _add_input_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--transcript", help="transcript .csv/.srt/.vtt/.txt/.json")
    parser.add_argument("--energy", help="audio-energy CSV (time,energy)")
    parser.add_argument("--wav", help="PCM WAV file to measure energy from")
    parser.add_argument("--wav-window", type=float, default=1.0,
                        help="WAV energy window in seconds (default 1.0)")
    parser.add_argument("--top", type=int, default=10,
                        help="highlight candidates to consider (default 10)")
    parser.add_argument("--min-gap", type=float, default=8.0,
                        help="minimum seconds between highlights (default 8)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="universal-rockstar-clipper",
        description=(
            "Find highlight moments in any video/stream and plan 9:16 clips. "
            "Only clip material you have the rights or campaign permission for."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser("analyze", help="score and list highlight moments")
    _add_input_args(p_analyze)
    p_analyze.add_argument("--out", help="write highlights JSON to this path")

    p_plan = sub.add_parser("plan", help="plan clips and export JSON/Markdown")
    _add_input_args(p_plan)
    p_plan.add_argument("--count", type=int, default=5, help="clips to plan (default 5)")
    p_plan.add_argument("--duration", type=float, default=45.0,
                        help="target clip seconds (default 45)")
    p_plan.add_argument("--min-duration", type=float, default=15.0)
    p_plan.add_argument("--max-duration", type=float, default=60.0)
    p_plan.add_argument("--source", help="source video path/name (recorded in the plan)")
    p_plan.add_argument("--source-duration", type=float,
                        help="source length in seconds, to clamp clip ranges")
    p_plan.add_argument("--out", help="write plan JSON to this path")
    p_plan.add_argument("--md", help="write plan Markdown to this path")
    p_plan.add_argument("--ffmpeg-out",
                        help="also write 9:16 ffmpeg commands to this shell script")
    p_plan.add_argument("--style", choices=sorted(_FILTERS), default="blur")
    p_plan.add_argument("--outdir", default="clips", help="clip output folder")

    p_ffmpeg = sub.add_parser("ffmpeg", help="generate 9:16 ffmpeg commands from a plan")
    p_ffmpeg.add_argument("--plan", required=True, help="plan JSON from `plan`")
    p_ffmpeg.add_argument("--source", required=True, help="source video file")
    p_ffmpeg.add_argument("--outdir", default="clips")
    p_ffmpeg.add_argument("--style", choices=sorted(_FILTERS), default="blur")
    p_ffmpeg.add_argument("--subtitles",
                          help="clip-relative subtitle file to burn in (optional)")
    p_ffmpeg.add_argument("--crf", type=int, default=18)
    p_ffmpeg.add_argument("--preset", default="medium")
    p_ffmpeg.add_argument("--out", help="write commands to this shell script")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "analyze":
            cues, energy = _load_inputs(args)
            highlights = find_highlights(cues, energy, top_n=args.top, min_gap=args.min_gap)
            payload = {
                "tool": "universal-rockstar-clipper",
                "version": __version__,
                "rights_reminder": RIGHTS_REMINDER,
                "highlights": [
                    {**asdict(h), "timecode": format_timestamp(h.time)}
                    for h in highlights
                ],
            }
            text = json.dumps(payload, indent=2, ensure_ascii=False)
            if args.out:
                _write_text(args.out, text + "\n")
                print(f"Wrote {len(highlights)} highlights to {args.out}")
            else:
                print(text)
            return 0

        if args.command == "plan":
            cues, energy = _load_inputs(args)
            highlights = find_highlights(
                cues, energy, top_n=max(args.top, args.count * 3), min_gap=args.min_gap
            )
            clips = plan_clips(
                highlights,
                cues=cues,
                count=args.count,
                target_duration=args.duration,
                min_duration=args.min_duration,
                max_duration=args.max_duration,
                source_duration=args.source_duration,
            )
            if not clips:
                print("No clips could be planned from the given inputs.", file=sys.stderr)
                return 1
            if args.out:
                _write_text(
                    args.out,
                    json.dumps(plan_to_dict(clips, args.source), indent=2,
                               ensure_ascii=False) + "\n",
                )
                print(f"Wrote plan JSON to {args.out}")
            if args.md:
                _write_text(args.md, render_plan_markdown(clips, args.source))
                print(f"Wrote plan Markdown to {args.md}")
            if args.ffmpeg_out:
                if not args.source:
                    print("error: --ffmpeg-out needs --source", file=sys.stderr)
                    return 2
                commands = ffmpeg_commands(
                    clips, source=args.source, outdir=args.outdir, style=args.style
                )
                _write_text(args.ffmpeg_out, "#!/bin/sh\nset -eu\n" + "\n".join(commands) + "\n")
                print(f"Wrote {len(commands)} ffmpeg commands to {args.ffmpeg_out}")
            if not (args.out or args.md or args.ffmpeg_out):
                print(render_plan_markdown(clips, args.source))
            else:
                for clip in clips:
                    print(
                        f"{clip.id} rank={clip.rank} "
                        f"{format_timestamp(clip.start)}->{format_timestamp(clip.end)} "
                        f"score={clip.score:.1f} hook={clip.hook!r}"
                    )
            return 0

        if args.command == "ffmpeg":
            data = json.loads(Path(args.plan).read_text(encoding="utf-8"))
            clips = clips_from_plan_dict(data)
            commands = ffmpeg_commands(
                clips,
                source=args.source,
                outdir=args.outdir,
                style=args.style,
                subtitles=args.subtitles,
                crf=args.crf,
                preset=args.preset,
            )
            script = "#!/bin/sh\nset -eu\n" + "\n".join(commands) + "\n"
            if args.out:
                _write_text(args.out, script)
                print(f"Wrote {len(commands)} ffmpeg commands to {args.out}")
            else:
                print(script, end="")
            return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

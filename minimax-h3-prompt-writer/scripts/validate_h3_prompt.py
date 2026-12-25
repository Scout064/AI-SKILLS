#!/usr/bin/env python3
"""Zero-dependency linter/validator for MiniMax H3 (Hailuo 3) prompts.

Checks schema compliance, field ordering, character/word budgets, keyframe
alignment lines, shot timestamps, legacy bracket camera tags, dialogue <d>
punctuation, off-screen voiceover lip-lock clause, speaker ID placement,
Ref2VA label consistency, retention markers, and common buzzwords.

Usage:
    python3 validate_h3_prompt.py prompt.txt
    python3 validate_h3_prompt.py prompt.txt --mode ref2va --duration 15 --char-limit 7000
    python3 validate_h3_prompt.py --mode fl2va --duration 8 < prompt.txt
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BASE_FIELDS = [
    "integrated_multimodal_description",
    "overall_soundscape",
    "non_diegetic_music",
]

REF_SECTIONS = [
    "subject_definitions",
    "summary",
    "retention_analysis",
    "detailed_description",
    "overall_soundscape",
    "non_diegetic_music",
]

VALID_TASK_TYPES = {
    "keyframe completion",
    "reference generation",
    "video editing",
    "video continuation",
    "audio reuse",
    "audio reference",
}

VISUAL_MARKERS = {
    "fully_preserved",
    "partially_preserved",
    "attribute_transfer",
    "weak_reference",
}

AUDIO_MARKERS = {
    "fully_copy",
    "partially_copy",
    "reference",
    "weak_reference",
}

LEGACY_CAMERA_TAGS = re.compile(
    r"\[(?:Zoom\s+(?:In|Out)|Push\s+In|Pull\s+Out|Pan\s+(?:Left|Right)|"
    r"Truck\s+(?:Left|Right)|Tilt\s+(?:Up|Down)|Pedestal\s+(?:Up|Down)|"
    r"Static(?:\s+Shot)?|Tracking\s+Shot|Arc\s+Shot|Shake\s+(?:Slightly|Strongly)|"
    r"Roll\s+(?:Clockwise|Counterclockwise)|POV|pan|zoom|static|tilt|truck|dolly)\]",
    re.IGNORECASE,
)

BUZZWORDS = re.compile(
    r"\b(cinematic|epic|beautiful|stunning|breathtaking|masterpiece|viral|"
    r"premium|hyper[- ]?realistic|ultra[- ]?detailed|8k|trending)\b",
    re.IGNORECASE,
)

ABSTRACT_MUSIC_MOODS = re.compile(
    r"\b(epic|emotional|sad|happy|inspiring|uplifting|dramatic|mysterious|"
    r"melancholic|heartwarming|intense|scary|magical|beautiful)\b",
    re.IGNORECASE,
)


def parse_sections(text: str, section_names: list[str], allow_colon: bool = True) -> dict[str, str]:
    """Extract named top-level sections in text."""
    pattern_names = "|".join(re.escape(name) for name in section_names)
    sep = r":?" if allow_colon else r":"
    header_re = re.compile(rf"^(?:#+\s*)?({pattern_names}){sep}\s*(.*)$", re.MULTILINE)
    matches = list(header_re.finditer(text))
    found: dict[str, str] = {}
    for idx, match in enumerate(matches):
        name = match.group(1)
        inline = match.group(2).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        rest = text[start:end].strip()
        body = f"{inline}\n{rest}".strip() if inline and rest else (inline or rest)
        found[name] = body
    return found


def check_header_order(text: str, expected: list[str], allow_colon: bool) -> tuple[list[str], list[str]]:
    pattern_names = "|".join(re.escape(name) for name in expected)
    sep = r":?" if allow_colon else r":"
    header_re = re.compile(rf"^(?:#+\s*)?({pattern_names}){sep}(?:\s|$)", re.MULTILINE)
    seen = [m.group(1) for m in header_re.finditer(text)]
    errors: list[str] = []
    warnings: list[str] = []
    missing = [name for name in expected if name not in seen]
    if missing:
        errors.append(f"Missing required sections/fields: {', '.join(missing)}")
    dupes = [name for name in expected if seen.count(name) > 1]
    if dupes:
        errors.append(f"Duplicate sections/fields: {', '.join(dupes)}")
    filtered = [name for name in seen if name in expected]
    expected_present = [name for name in expected if name in seen]
    if filtered != expected_present:
        errors.append(f"Section order is {filtered}, expected {expected_present}")
    return errors, warnings


def count_sentences(paragraph: str) -> int:
    cleaned = paragraph.strip()
    if not cleaned or cleaned.upper() == "N/A":
        return 0
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", cleaned) if p.strip()]
    return len(parts)


def count_english_body_words(body: str) -> tuple[int, int]:
    """Return (total_whitespace_tokens, approx_english_words_excl_dialogue_and_tags)."""
    total_tokens = len(body.split())
    stripped = re.sub(r"<d>.*?</d>", " ", body, flags=re.DOTALL)
    stripped = re.sub(r"<[^>]+>", " ", stripped)
    stripped = re.sub(r"\[Shot\s+\d+\]", " ", stripped)
    stripped = re.sub(r"\bAt\s+\d{2}:\d{2}\.\d{3},?", " ", stripped)
    stripped = re.sub(r"\(S\d+(?:,S\d+)*\)", " ", stripped)
    stripped = re.sub(r'"[^"]*"', " ", stripped)
    approx_en = len([w for w in stripped.split() if re.search(r"[A-Za-z]", w)])
    return total_tokens, approx_en


def validate_shots(body: str, duration: int | None, errors: list[str], warnings: list[str]) -> int:
    shot_matches = list(re.finditer(r"\[Shot\s+(\d+)\]([^\[]*)", body))
    if not shot_matches:
        warnings.append("No [Shot 1] marker found in description body.")
        return 0

    shot_nums = [int(m.group(1)) for m in shot_matches]
    if shot_nums[0] != 1:
        errors.append(f"First shot must be [Shot 1], found [Shot {shot_nums[0]}].")
    if shot_nums != list(range(1, len(shot_nums) + 1)):
        warnings.append(f"Shot numbers are not sequential 1..N: {shot_nums}")

    # [Shot 1] must not start with a timestamp
    shot1_head = shot_matches[0].group(2).lstrip()
    if re.match(r"^At\s+\d{2}:\d{2}\.\d{3}\b", shot1_head) or re.match(r"^\d{2}:\d{2}\.\d{3}\b", shot1_head):
        errors.append("[Shot 1] must never have a timestamp.")

    prev_t = 0.0
    for match in shot_matches[1:]:
        num = int(match.group(1))
        head = match.group(2).lstrip()
        ts = re.match(r"^At\s+(\d{2}):(\d{2})\.(\d{3}),", head)
        if not ts:
            errors.append(f"[Shot {num}] must start with 'At MM:SS.sss,' (strict millisecond format).")
            continue
        mm, ss, ms = int(ts.group(1)), int(ts.group(2)), int(ts.group(3))
        t_sec = mm * 60 + ss + ms / 1000.0
        if t_sec <= prev_t:
            errors.append(f"[Shot {num}] timestamp {mm:02d}:{ss:02d}.{ms:03d} is not strictly greater than previous ({prev_t:.3f}s).")
        if duration is not None and t_sec >= duration:
            errors.append(f"[Shot {num}] timestamp {t_sec:.3f}s must be strictly less than duration ({duration}s).")
        if t_sec - prev_t < 1.5:
            warnings.append(f"Shot ending at {t_sec:.3f}s is shorter than 1.5s ({t_sec - prev_t:.2f}s); motion may blur.")
        prev_t = t_sec

    if duration is not None and len(shot_matches) > 1 and (duration - prev_t) < 1.5:
        warnings.append(f"Final shot duration ({duration - prev_t:.2f}s) is under 1.5s; motion may be cut off.")

    return max(shot_nums)


def validate_dialogue_and_voiceover(body: str, duration: int | None, errors: list[str], warnings: list[str]) -> None:
    d_blocks = list(re.finditer(r"<d>(.*?)</d>", body, flags=re.DOTALL))
    open_count = len(re.findall(r"<d>", body))
    close_count = len(re.findall(r"</d>", body))
    if open_count != close_count:
        errors.append(f"Unbalanced dialogue tags: {open_count} <d> vs {close_count} </d>.")

    total_spoken_words = 0
    for idx, match in enumerate(d_blocks, start=1):
        content = match.group(1).strip()
        lang_match = re.match(r"^\[([A-Za-z][A-Za-z\s-]*)\]\s*(.+)$", content, flags=re.DOTALL)
        if not lang_match:
            errors.append(f"Dialogue block #{idx} must start with '[Language] ' (found: {content[:40]!r}).")
            continue
        spoken = lang_match.group(2).strip()
        total_spoken_words += len(spoken.split())
        if not re.search(r"[.!?]$", spoken) and not spoken.endswith("<cutoff>") and not spoken.endswith("<scenetrans>"):
            warnings.append(f"Dialogue block #{idx} should end with '.', '?', or '!' before </d>: {spoken!r}")
        if re.search(r"[~•●▪◆★☆]|!!|\?\?|[\U00010000-\U0010ffff]", spoken):
            warnings.append(f"Dialogue block #{idx} contains disallowed decorative punctuation/emoji: {spoken!r}")

    if duration is not None and total_spoken_words > 0:
        est_max = int(duration * 2.7) + 2
        if total_spoken_words > est_max:
            warnings.append(
                f"Dialogue word count ({total_spoken_words} words) may exceed natural {duration}s pacing "
                f"(rough ceiling ~{int(duration * 2.5)} words at 2.5 wps)."
            )

    # Off-screen voiceover lip-lock check
    for vo_match in re.finditer(r"off-screen voiceover", body, flags=re.IGNORECASE):
        window = body[vo_match.start() : vo_match.start() + 360]
        if not re.search(r"lips remain completely closed", window, flags=re.IGNORECASE):
            errors.append("Off-screen voiceover is missing mandatory clause: 'while his/her/their lips remain completely closed.'")


def validate_audio_sections(
    soundscape: str,
    music: str,
    body: str,
    errors: list[str],
    warnings: list[str],
) -> None:
    if not soundscape:
        errors.append("overall_soundscape is empty (write 1-4 English sentences, or N/A only for intentional total silence).")
    elif soundscape.upper() == "N/A":
        warnings.append("overall_soundscape is N/A; confirm intentional total silence is desired.")
    else:
        n_sent = count_sentences(soundscape)
        if not (1 <= n_sent <= 4):
            warnings.append(f"overall_soundscape has {n_sent} sentences; official guide specifies 1-4 sentences.")
        if "<d>" in soundscape:
            errors.append("Dialogue <d> tags must not appear in overall_soundscape.")

    if not music:
        errors.append("non_diegetic_music is empty (write 1-3 English sentences, or N/A if no background score).")
    elif music.upper() != "N/A":
        n_sent = count_sentences(music)
        if not (1 <= n_sent <= 3):
            warnings.append(f"non_diegetic_music has {n_sent} sentences; official guide specifies 1-3 sentences.")
        moods = sorted(set(m.group(0).lower() for m in ABSTRACT_MUSIC_MOODS.finditer(music)))
        if moods:
            warnings.append(
                f"non_diegetic_music contains abstract mood words ({', '.join(moods)}); "
                "use instrumentation, tempo, rhythm, and dynamics instead."
            )
    else:
        if re.search(r"\b(background score|non-diegetic music|soundtrack swells)\b", body, flags=re.IGNORECASE):
            errors.append("Contradiction: non_diegetic_music is N/A, but description requests background score/music.")


def detect_mode(text: str) -> str:
    if re.search(r"^(?:#+\s*)?subject_definitions:?\s*$", text, re.MULTILINE):
        return "ref2va"
    first_line = text.strip().splitlines()[0].strip() if text.strip() else ""
    if "fully referenced" in first_line and "<Picture 1>" in first_line:
        return "i2va"
    if "Picture 1" in first_line and "Picture 2" in first_line and "aligns with" in first_line:
        return "fl2va"
    if "<Picture 1>" in first_line and "aligns with" in first_line and "Picture 2" not in first_line:
        return "l2va"
    return "t2va"


def validate_prompt(text: str, mode: str, duration: int | None, char_limit: int) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    text = text.strip()
    stats: dict = {"mode": mode, "chars": len(text), "char_limit": char_limit}

    if not text:
        return ["Prompt is empty."], [], stats

    if len(text) > char_limit:
        errors.append(f"Prompt length {len(text)} chars exceeds configured limit of {char_limit} chars.")

    # Legacy bracket camera tags
    legacy_hits = sorted(set(m.group(0) for m in LEGACY_CAMERA_TAGS.finditer(text)))
    if legacy_hits:
        errors.append(
            f"Disallowed legacy bracket camera tags found: {', '.join(legacy_hits)}. "
            "Write natural English camera sentences (Movement Type + Amplitude + Speed)."
        )

    # Conflicting camera pairs inside a single prompt
    if re.search(r"\bdolly in\b|\bpush(?:es)? in\b", text, re.IGNORECASE) and re.search(r"\bzoom(?:s)? out\b", text, re.IGNORECASE):
        warnings.append("Prompt contains both push/dolly in and zoom out; verify they are not contradicting within the same shot.")

    if mode in {"t2va", "i2va", "fl2va", "l2va"}:
        h_err, h_warn = check_header_order(text, BASE_FIELDS, allow_colon=False)
        errors.extend(h_err)
        warnings.extend(h_warn)
        sections = parse_sections(text, BASE_FIELDS, allow_colon=False)
        body = sections.get("integrated_multimodal_description", "")
        soundscape = sections.get("overall_soundscape", "")
        music = sections.get("non_diegetic_music", "")

        # Alignment line checks
        first_line = text.splitlines()[0].strip()
        last_shot = validate_shots(body, duration, errors, warnings)
        if mode == "t2va":
            if not first_line.startswith("integrated_multimodal_description:"):
                errors.append("T2VA must have no alignment line and start directly with 'integrated_multimodal_description:'.")
        elif mode == "i2va":
            expected_i2va = "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced."
            if first_line != expected_i2va:
                errors.append(f"I2VA line 1 must be exact:\n  Expected: {expected_i2va}\n  Found:    {first_line}")
        elif mode == "fl2va":
            fl_re = re.compile(
                r"^How the reference pictures align with the target video — "
                r"Picture 1 \(from Shot 1\) aligns with the 0\.00-second mark of the target video; "
                r"Picture 2 \(from Shot (\d+)\) aligns with the (\d+\.\d{2})-second mark of the target video\.$"
            )
            m = fl_re.match(first_line)
            if not m:
                errors.append("FL2VA line 1 does not match the official alignment template (check dash '—', Shot N, and S.SS).")
            else:
                if last_shot and int(m.group(1)) != last_shot:
                    errors.append(f"FL2VA Shot N ({m.group(1)}) does not match actual last shot ({last_shot}).")
                if duration is not None and m.group(2) != f"{duration:.2f}":
                    errors.append(f"FL2VA S.SS ({m.group(2)}) does not match duration ({duration:.2f}).")
        elif mode == "l2va":
            l_re = re.compile(
                r"^How the reference pictures align with the target video — "
                r"<Picture 1> \(from \[Shot (\d+)\]\) aligns with the (\d+\.\d{2})-second mark of the target video\.$"
            )
            m = l_re.match(first_line)
            if not m:
                errors.append("L2VA line 1 does not match the official alignment template (check dash '—', [Shot N], and S.SS).")
            else:
                if last_shot and int(m.group(1)) != last_shot:
                    errors.append(f"L2VA [Shot N] ({m.group(1)}) does not match actual last shot ({last_shot}).")
                if duration is not None and m.group(2) != f"{duration:.2f}":
                    errors.append(f"L2VA S.SS ({m.group(2)}) does not match duration ({duration:.2f}).")

        total_toks, en_words = count_english_body_words(body)
        stats["body_tokens"] = total_toks
        stats["body_english_words"] = en_words
        if en_words < 25:
            warnings.append(f"Base description is very short ({en_words} words); verify subject, scene, action, style, and camera are covered.")

        validate_dialogue_and_voiceover(body, duration, errors, warnings)
        validate_audio_sections(soundscape, music, body, errors, warnings)
        buzz = sorted(set(m.group(0).lower() for m in BUZZWORDS.finditer(body)))
        if buzz:
            warnings.append(f"Abstract buzzwords found in description ({', '.join(buzz)}); prefer concrete visuals/optics.")

    elif mode == "ref2va":
        h_err, h_warn = check_header_order(text, REF_SECTIONS, allow_colon=True)
        errors.extend(h_err)
        warnings.extend(h_warn)
        sections = parse_sections(text, REF_SECTIONS, allow_colon=True)
        subj_def = sections.get("subject_definitions", "")
        summary = sections.get("summary", "")
        retention = sections.get("retention_analysis", "")
        body = sections.get("detailed_description", "")
        soundscape = sections.get("overall_soundscape", "")
        music = sections.get("non_diegetic_music", "")

        # Extract defined labels (lines starting with <Label N>)
        label_re = re.compile(r"^<(Subject|Picture|Video|Audio)\s+(\d+)>", re.MULTILINE)
        defined_labels = [f"<{m.group(1)} {m.group(2)}>" for m in label_re.finditer(subj_def)]
        if not defined_labels:
            errors.append("subject_definitions contains no defined <Subject N>/<Picture N>/<Video N>/<Audio N> lines.")

        # Summary prefix
        sum_match = re.match(r"^\[([^\]]+)\]\s*(.*)$", summary, flags=re.DOTALL)
        if not sum_match:
            errors.append("summary must begin with a square-bracketed [task_type] prefix.")
        else:
            raw_types = [t.strip() for t in sum_match.group(1).split("+")]
            if len(raw_types) != len(set(raw_types)):
                errors.append(f"Duplicate task types in summary prefix: {raw_types}")
            unknown = [t for t in raw_types if t not in VALID_TASK_TYPES]
            if unknown:
                errors.append(f"Invalid task type(s) in summary prefix: {unknown}. Allowed: {sorted(VALID_TASK_TYPES)}")
            if "video editing" in raw_types and not sum_match.group(2).startswith("The target video is an edited version of <Video 1>."):
                errors.append("video editing summary must start immediately with: 'The target video is an edited version of <Video 1>.'")
            # No new labels in summary
            sum_labels = set(f"<{m.group(1)} {m.group(2)}>" for m in re.finditer(r"<(Subject|Picture|Video|Audio)\s+(\d+)>", summary))
            undeclared_sum = sorted(sum_labels - set(defined_labels))
            if undeclared_sum:
                errors.append(f"summary introduces undeclared reference labels: {undeclared_sum}")

        # Retention analysis checks
        if re.search(r"\(S\d+(?:,S\d+)*\)", retention):
            errors.append("retention_analysis must not contain (Sx) speaker IDs.")
        ret_lines = [ln.strip() for ln in retention.splitlines() if ln.strip()]
        ret_labels: list[str] = []
        for ln in ret_lines:
            lm = re.match(r"^<(Subject|Picture|Video|Audio)\s+(\d+)>", ln)
            if not lm:
                continue
            ltype = lm.group(1)
            lbl = f"<{ltype} {lm.group(2)}>"
            ret_labels.append(lbl)
            marker_m = re.search(r":\s*([a-z_]+)\b", ln)
            allowed = AUDIO_MARKERS if ltype == "Audio" else VISUAL_MARKERS
            if not marker_m or marker_m.group(1) not in allowed:
                found_mk = marker_m.group(1) if marker_m else "<none>"
                errors.append(f"Invalid retention marker '{found_mk}' for {lbl}. Allowed: {sorted(allowed)}")

        missing_ret = [lbl for lbl in defined_labels if lbl not in ret_labels]
        extra_ret = [lbl for lbl in ret_labels if lbl not in defined_labels]
        if missing_ret:
            errors.append(f"Labels missing from retention_analysis: {missing_ret}")
        if extra_ret:
            errors.append(f"Labels in retention_analysis not defined in subject_definitions: {extra_ret}")

        # Check detailed_description intro before [Shot 1]
        if "[Shot 1]" in body:
            intro = body.split("[Shot 1]", 1)[0].strip()
            if not intro:
                warnings.append("Ref2VA detailed_description should open with 1-2 style sentences before [Shot 1].")
        validate_shots(body, duration, errors, warnings)
        total_toks, en_words = count_english_body_words(body)
        stats["detailed_description_tokens"] = total_toks
        stats["detailed_description_english_words"] = en_words
        if not (350 <= en_words <= 500):
            warnings.append(
                f"Ref2VA detailed_description is ~{en_words} English words ({total_toks} raw tokens); "
                "official generation target is 350-500 English words (exempt if dialogue-dense or video editing)."
            )

        # Undeclared labels used in detailed_description (note: <Picture N> cited inside Subject N is allowed only as source)
        subject_source_pics = set(f"<Picture {m.group(1)}>" for m in re.finditer(r"<Picture\s+(\d+)>", subj_def))
        body_labels = set(f"<{m.group(1)} {m.group(2)}>" for m in re.finditer(r"<(Subject|Picture|Video|Audio)\s+(\d+)>", body))
        allowed_body = set(defined_labels) | subject_source_pics
        unknown_body = sorted(body_labels - allowed_body)
        if unknown_body:
            errors.append(f"detailed_description uses undeclared labels: {unknown_body}")

        validate_dialogue_and_voiceover(body, duration, errors, warnings)
        validate_audio_sections(soundscape, music, body, errors, warnings)
        buzz = sorted(set(m.group(0).lower() for m in BUZZWORDS.finditer(body)))
        if buzz:
            warnings.append(f"Abstract buzzwords found in detailed_description ({', '.join(buzz)}); prefer concrete visuals/optics.")

        # Check total file count hint (unique Picture/Video/Audio cited in subject_definitions)
        all_media = set(f"<{m.group(1)} {m.group(2)}>" for m in re.finditer(r"<(Picture|Video|Audio)\s+(\d+)>", subj_def))
        stats["referenced_media_files"] = len(all_media)
        if len(all_media) > 12:
            errors.append(f"Referenced media count ({len(all_media)}) exceeds the hard 12-file mixed Ref2VA cap.")
    else:
        return [f"Unknown mode: {mode}"], [], stats

    return errors, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a MiniMax H3 video generation prompt.")
    parser.add_argument("file", nargs="?", help="Path to prompt text file (reads stdin if omitted).")
    parser.add_argument("--mode", choices=["auto", "t2va", "i2va", "fl2va", "l2va", "ref2va"], default="auto")
    parser.add_argument("--duration", type=int, default=None, help="Target clip duration in integer seconds (4-15).")
    parser.add_argument("--char-limit", type=int, default=7000, help="Character limit (7000 API, 50000 H3-Max, 2000 restricted web UI).")
    args = parser.parse_args()

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    if args.duration is not None and not (4 <= args.duration <= 15):
        print(f"ERROR: Duration {args.duration}s is outside the valid MiniMax H3 range (4-15s integer).")
        return 1

    mode = detect_mode(text) if args.mode == "auto" else args.mode
    errors, warnings, stats = validate_prompt(text, mode, args.duration, args.char_limit)

    print(f"Mode: {stats['mode']} | Length: {stats['chars']} / {stats['char_limit']} chars", end="")
    if "body_english_words" in stats:
        print(f" | Body: ~{stats['body_english_words']} EN words ({stats['body_tokens']} tokens)")
    elif "detailed_description_english_words" in stats:
        print(
            f" | detailed_description: ~{stats['detailed_description_english_words']} EN words "
            f"({stats['detailed_description_tokens']} tokens) | Media refs: {stats['referenced_media_files']}"
        )
    else:
        print()

    for err in errors:
        print(f"ERROR: {err}")
    for warn in warnings:
        print(f"WARNING: {warn}")

    if not errors and not warnings:
        print("OK: Prompt passed all structural and heuristic checks.")
    elif not errors:
        print(f"PASS WITH WARNINGS ({len(warnings)} warning(s)).")
    else:
        print(f"FAIL ({len(errors)} error(s), {len(warnings)} warning(s)).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

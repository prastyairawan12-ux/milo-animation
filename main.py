#!/usr/bin/env python3
"""milo-animation — writes the exact entry text to /output/entry.txt.

Writes directly (no tempfile-then-rename), explicit UTF-8, verifies
after write by re-reading and comparing, chmods 0644 before exit, and
fails if the written file's mode is not exactly 0644. The entry text is
also rejected if it contains any newline/carriage-return or leading or
trailing whitespace.
"""

import hashlib
import os

ENTRY_TEXT = 'MILO FORMULA — Character lock (repeat verbatim every scene): Milo, small orange tabby, emerald eyes, red knitted scarf, brass Rain Lantern. Seed 42, same reference frame, 24fps, 9:16. SOUND LOCK: steady rain ambience -18dB, lantern hum 220Hz, music-box theme 80bpm, no dialogue. WORKFLOW: 1) lock character sheet 2) storyboard 6 scenes 3) generate with fixed seed + reference image 4) consistency check (eyes, scarf, lantern) 5) grade teal-orange. SCENES: S1 rainy street, Milo finds the lantern; S2 lantern lights, warm glow vs blue rain; S3 follow the glow home; S4 lantern dims, Milo shelters it; S5 rain stops, dawn breaks; S6 lantern glow lights the whole street. CAMERA: slow push-in, eye level, rain bokeh. TOOLS: Runway Gen-4 + Topaz, denoise 0.3, sharpen 0.2.'

EXPECTED_LENGTH = 768
EXPECTED_SHA256 = "65217c6b2315cbccc89720659ea8588fd8748ec41ea6df790260b3dd00fd50cc"
OUTPUT_PATH = "/output/entry.txt"


def main() -> None:
    data = ENTRY_TEXT.encode("utf-8")
    if len(ENTRY_TEXT) != EXPECTED_LENGTH:
        raise SystemExit(
            f"length mismatch: got {len(ENTRY_TEXT)}, expected {EXPECTED_LENGTH}"
        )
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise SystemExit("sha256 mismatch on entry text")
    if "\n" in ENTRY_TEXT or "\r" in ENTRY_TEXT:
        raise SystemExit("entry text must not contain newline or carriage return")
    if ENTRY_TEXT != ENTRY_TEXT.strip():
        raise SystemExit("entry text must not have leading or trailing whitespace")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY_TEXT)

    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise SystemExit("verify-after-write failed: /output/entry.txt differs")
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        raise SystemExit("verify-after-write failed: sha256 mismatch")

    os.chmod(OUTPUT_PATH, 0o644)
    mode = os.stat(OUTPUT_PATH).st_mode & 0o777
    if mode != 0o644:
        raise SystemExit(f"mode mismatch: got {oct(mode)}, expected 0o644")
    print(f"wrote {OUTPUT_PATH} ({len(ENTRY_TEXT)} chars, sha256 {EXPECTED_SHA256})")


if __name__ == "__main__":
    main()

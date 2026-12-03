"""Wallet horoscope for next week.

Writes the week's one-line horoscope to entry.txt in the output
directory chosen by the environment, then reads it back to prove
the bytes on disk are exactly the bytes we intended.
"""

import hashlib
import os
import stat

HOROSCOPE = (
    "Next week your wallet finally 10x's \u2014 the gas fee. "
    "Your coin stays exactly where it died."
)


def pick_output_dir():
    """Prefer MAKEFUN_OUTPUT_DIR, then OUTPUT_DIR, then /output."""
    for name in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return value
    return "/output"


def word_count(text):
    """Count words the simple way: split on whitespace."""
    return len(text.split())


def main():
    line = HOROSCOPE

    # The brief caps the line at 140 characters and 20 words.
    assert 1 <= len(line) <= 140, "line must be 1-140 characters"
    assert word_count(line) <= 20, "line must be at most 20 words"

    payload = line.encode("utf-8")
    assert not payload.endswith(b"\n"), "no trailing newline allowed"
    expected_digest = hashlib.sha256(payload).hexdigest()

    out_dir = pick_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    with open(target, "wb") as handle:
        handle.write(payload)
    os.chmod(target, 0o644)

    # Read back and confirm: same bytes, same digest, same mode.
    with open(target, "rb") as handle:
        on_disk = handle.read()
    assert on_disk == payload, "read-back bytes differ from what was written"
    assert hashlib.sha256(on_disk).hexdigest() == expected_digest, (
        "read-back sha256 mismatch"
    )
    mode = stat.S_IMODE(os.stat(target).st_mode)
    assert mode == 0o644, "entry.txt must be mode 0644"

    print(f"wrote {len(payload)} bytes to {target} (sha256 {expected_digest})")


if __name__ == "__main__":
    main()

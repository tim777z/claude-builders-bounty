"""Regression tests for stdin byte-cap hardening.

The stdin adapter must enforce the same 1 MiB byte cap as the file adapter.
A character-count cap would allow multi-byte payloads to consume ~4x memory.
"""

from __future__ import annotations

import io
import unittest

from changelog_skill.git import MAX_INPUT_BYTES, read_commits_from_stdin
from changelog_skill.model import SourceError


class StdinByteCapTests(unittest.TestCase):
    def test_rejects_multibyte_payload_over_byte_cap(self) -> None:
        # 300k 4-byte chars = 1.2MB bytes but only 300k characters. A
        # character-based read would incorrectly accept this.
        payload = "\U0001F600" * 300_000
        self.assertGreater(len(payload.encode("utf-8")), MAX_INPUT_BYTES)
        # Simulate a text stream without a binary buffer (like StringIO).
        stream = io.StringIO(payload)
        with self.assertRaisesRegex(SourceError, "1 MiB safety limit"):
            read_commits_from_stdin(stream)

    def test_accepts_multibyte_payload_under_byte_cap(self) -> None:
        payload = "\U0001F600" * 1000  # 4000 bytes, well under cap
        stream = io.StringIO(payload)
        self.assertEqual(read_commits_from_stdin(stream), payload)

    def test_normalizes_crlf_from_stdin(self) -> None:
        stream = io.StringIO("a\r\nb\rc\n")
        self.assertEqual(read_commits_from_stdin(stream), "a\nb\nc\n")


if __name__ == "__main__":
    unittest.main()

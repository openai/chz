import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ([], "Unigram: 3/9 next words correct"),
        (["model=Bigram"], "Bigram: 6/9 next words correct"),
        (["model=Bigram", "model.min_count=2"], "Bigram: 5/9 next words correct"),
    ],
)
def test_next_word_example(args: list[str], expected: str) -> None:
    output = subprocess.check_output(
        [sys.executable, "-m", "examples.next_word.run", *args],
        cwd=Path(__file__).resolve().parents[1],
        text=True,
    )
    assert output.strip() == expected

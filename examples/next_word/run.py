"""Train a word-frequency baseline or a bigram model and score held-out predictions."""

from abc import ABC, abstractmethod
from collections import Counter, defaultdict
from collections.abc import Callable
from itertools import pairwise
from pathlib import Path

import chz


@chz.chz
class Corpus:
    train: Path = Path(__file__).with_name("train.txt")
    validation: Path = Path(__file__).with_name("validation.txt")


def read_pairs(path: Path) -> list[tuple[str, str]]:
    """Each line is a separate sentence. Never pair words across line breaks."""
    pairs: list[tuple[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        pairs.extend(pairwise(line.split()))
    if not pairs:
        raise ValueError(f"{path} needs a line with at least two words")
    return pairs


class Model(ABC):
    @abstractmethod
    def fit(self, pairs: list[tuple[str, str]]) -> Callable[[str], str]: ...


@chz.chz
class Unigram(Model):
    """Always predict the most frequent next word in the training corpus."""

    def fit(self, pairs: list[tuple[str, str]]) -> Callable[[str], str]:
        counts = Counter(word for _, word in pairs)
        most_common = counts.most_common(1)[0][0]
        return lambda previous: most_common


@chz.chz
class Bigram(Model):
    """Use the previous word when it has enough training observations."""

    min_count: int = chz.field(default=1, doc="Minimum observations of the previous word.")

    @chz.validate
    def check_min_count(self) -> None:
        if self.min_count < 1:
            raise ValueError("min_count must be at least one")

    def fit(self, pairs: list[tuple[str, str]]) -> Callable[[str], str]:
        fallback = Unigram().fit(pairs)
        counts: dict[str, Counter[str]] = defaultdict(Counter)
        for previous, word in pairs:
            counts[previous][word] += 1
        predictions = {
            previous: words.most_common(1)[0][0]
            for previous, words in counts.items()
            if words.total() >= self.min_count
        }

        def predict(previous: str) -> str:
            if previous in predictions:
                return predictions[previous]
            return fallback(previous)

        return predict


def run(corpus: Corpus, model: Model = Unigram()) -> None:
    predict = model.fit(read_pairs(corpus.train))
    validation = read_pairs(corpus.validation)
    correct = sum(predict(previous) == word for previous, word in validation)
    print(f"{type(model).__name__}: {correct}/{len(validation)} next words correct")


if __name__ == "__main__":
    chz.entrypoint(run)

# Configure a next-word prediction experiment

Train two small models on the same text and compare their predictions on held-out sentences.
The example uses Python's standard library and `chz`. From the repository root, install the
checkout and run the word-frequency baseline.

```console
$ python -m pip install -e .
$ python examples/next_word/run.py
Unigram: 3/9 next words correct
```

The baseline always guesses `then`, the most frequent next word in [the training sentences](train.txt).
Select `Bigram` to predict from the preceding word instead. For example, after `turn` it guesses
`left`. Raise its observation threshold to use the baseline for words seen fewer than twice.

```console
$ python examples/next_word/run.py model=Bigram
Bigram: 6/9 next words correct
$ python examples/next_word/run.py model=Bigram model.min_count=2
Bigram: 5/9 next words correct
```

In [run.py](run.py), the entry point takes a `Corpus` and a `Model`. With no arguments, `chz`
constructs the corpus from its default paths and uses the default `Unigram` model.
`model=Bigram` selects another implementation and makes its
`model.min_count` field available. Run `python examples/next_word/run.py model=Bigram --help`
to see the fields for this configuration.

To try another dataset, point the nested `Corpus` fields at two UTF-8 files.

```shell
python examples/next_word/run.py model=Bigram corpus.train=train.txt corpus.validation=held-out.txt
```

Use one sentence per line. Each adjacent pair of whitespace-separated words supplies a previous
word and a target. The model fits on the training pairs only. The printed score counts correct
predictions across the validation pairs.

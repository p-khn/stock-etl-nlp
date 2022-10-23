from __future__ import annotations

import nltk

PACKAGES = [
    "averaged_perceptron_tagger",
    "averaged_perceptron_tagger_eng",
]


def main() -> None:
    for package in PACKAGES:
        nltk.download(package, quiet=False)


if __name__ == "__main__":
    main()

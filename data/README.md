# Corpus v1

The [input manifest](sources.json) pins two public lists published by **cfreshman**. Its revision-specific URLs, raw SHA-256 digests and counts are part of the experiment. The second list contains only the additional guesses.

| Raw file | Rows | SHA-256 before parsing |
|---|---:|---|
| [wordle-answers-alphabetical.txt](https://gist.github.com/cfreshman/a03ef2cba789d8cf00c08f767e0fad7b) | 2,315 | `5209b35f823f8b80f0404f863bd80df06d6a966c6eb1016d69f38badc6eed5d0` |
| [wordle-allowed-guesses.txt](https://gist.github.com/cfreshman/cdcdf777450c5b5301e439061d29694c) | 10,657 | `99be2e38dadf3e26952af7cb4d963f65b632d5de91aa99e5ce308e4dc9617b65` |

The [MIT license](../LICENSE) covers the project software. Redistribution rights for the word lists remain unconfirmed. Raw and normalized lists stay in the ignored `data/cache/` directory. Check permissions before redistributing either form.

From the repository root run `python -m scale.corpus`. It downloads missing raw files, checks the bytes against the manifest and rejects incorrect row counts, duplicates, overlap or anything other than five lowercase ASCII letters per word. It sorts the answers and the union independently in ASCII order. Both outputs use one word per line with LF, including one final LF, and no header or byte order mark.

| [Normalized v1](normalized-v1.json) | Rows | SHA-256 |
|---|---:|---|
| answers.txt | 2,315 | `f40e47975cf360ff9febe7d49c8e285054d8fa3fb9644cea575922060951d6ee` |
| legal.txt | 12,972 | `feacc549249b5dcb43e2799fbbcda14ebc33d55904fb15d043779104e60c1579` |

Use `python -m scale.corpus --check` to verify all four files offline. Replays do the same before drawing any boards. If raw bytes differ, stop and inspect their provenance. Use `python -m scale.corpus --download` to explicitly retrieve both pinned revisions again. For disconnected machines, preserve both original files byte for byte and run `python -m scale.corpus --local /path/to/raw-directory` with their exact filenames. The local path uses the same checks and never downloads a replacement. A change of corpus requires a new version and separate results.

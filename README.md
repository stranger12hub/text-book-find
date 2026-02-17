# 12th Standard Textbook Question Detection & Mapping Engine

This repository implements a strict source-locked mapping engine that:

- maps user questions to stored official subject textbook question entries,
- uses only uploaded subject textbook assets,
- returns either an exact structured textbook match block or a strict not-found block.

## Run tests

```bash
python -m unittest discover -s tests -v
```

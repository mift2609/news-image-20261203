[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/mift2609/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/mift2609/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World in One Day — 3 December 2026

A single 1024x1024 newspaper front page summing up world news of
Thursday 3 December 2026, drawn entirely by `main.py`.

![The World in One Day](entry.png)

## The stories

- **Lead — Kim in Beijing:** Kim Jong Un arrives in Beijing for his
  first state visit to China in 15 years; Xi Jinping welcomes him.
- **Wall Street — Buffett dies at 96:** Tributes pour in for the
  investing legend.
- **India — Parliament grows to 850 seats:** The Lok Sabha passes the
  Delimitation Bill with 363 votes; 33% women's quota.
- **Mauritania — Boat capsizes:** At least 50 dead; hundreds feared
  lost at sea.
- **California — Storm threatens Los Angeles:** Life-threatening flash
  floods feared in the south.
- **Kyiv — Strike hits UK envoy home:** A Russian attack damages the
  residence of the British ambassador.
- **Oil — Brent above $96 a barrel:** Strait of Hormuz shipping fears
  lift crude prices.

Sources: Reuters, BBC, AP.

## How it is made

`main.py` is pure Python standard library — no Pillow, no external
fonts, no network, no randomness, no clock. It implements its own
PNG encoder (zlib + CRC32), its own drawing primitives (rect, line,
circle, polygon, star) and its own embedded 5x7 bitmap font, then
draws the whole front page procedurally: masthead, lead hero panel
(red-carpet welcome, Great Hall silhouette, Chinese and North Korean
flags) and a grid of six story panels.

The output is deterministic: running the program twice produces a
byte-identical PNG.

## How to run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024, under 1 MiB). Verify
determinism with:

```sh
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png
```

## License

MIT — see [LICENSE](LICENSE).

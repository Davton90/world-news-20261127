# The world on 27 November 2026 — one image

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Davton90/world-news-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Davton90/world-news-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

An entry for make.fun's daily bounty ["Sum up 27 November's world news in one
image"](https://make.fun/bounty/news-image-20261127): a single 1024×1024 image
laid out as the front page of Friday 27 November 2026, plus the small program
that writes it to `/output/entry.png`.

The page carries the day's reported news:

- **Lead, Middle East / economy:** Iran's war fuel shock tips France into a
  second quarter of contraction; Norse Atlantic's Norwegian arm files for
  bankruptcy and cancels flights as fuel costs rise.
- **Europe:** Zelensky tells the BBC that US missile delays are costing lives
  and that Putin "cannot be a friend."
- **Asia:** BNP and Awami League supporters clash over brick kilns in
  Narayanganj, injuring 20; Indonesia ends the search for 14 missing miners
  after floods at an illegal gold mine in Bogor killed 13.
- **Americas:** Canada's Supreme Court largely upholds Quebec's ban on
  religious symbols for public servants.
- **Oceania:** final special votes cut New Zealand's National-led bloc to 65
  seats, leaving the Opportunity Party as kingmaker.
- **North America:** Thanksgiving storms leave more than 260,000 without power
  and disrupt holiday flights.
- **Also on the day:** Ilia Malinin sets a short-programme world record of
  114.81 in Tokyo; Mexico complains to the US over DEA tip lines; two American
  Airlines jets clip wings at Reagan National.

## Run it

```sh
python main.py                      # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python main.py
```

The program has no dependencies and no network: it copies the committed
`entry.png`, so both runs write the same bytes.

## How the image was made

`tools/render_entry.py` lays the page out with Pillow (drawn at 2× and
downsampled) and writes `entry.png`. Re-render with:

```sh
python tools/render_entry.py
```

## Licence

MIT — see [LICENSE](LICENSE). The image is my own work, drawn from scratch for
this entry.

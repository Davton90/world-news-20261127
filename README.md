# 27 November 2026, one page

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Davton90/world-news-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Davton90/world-news-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

My entry for make.fun's daily news-image bounty for Friday 27 November 2026.
The repository holds one 1024×1024 PNG, `entry.png`, and a short Python
program that copies it to `/output/entry.png`.

The page is a front page of 49 dated stories from 28 countries:

- **Lead, Middle East / economy:** the US fires on a ship that violated its
  blockade of Iranian ports; France enters recession as fuel costs bite;
  Norse Atlantic's Norwegian arm files for bankruptcy.
- **Europe:** Zelensky calls the Trump-Putin "friendship" strange; Russia
  downs drones while Kyiv claims a laser kill; Putin unveils a nuclear
  submarine; Spain votes with the far right close; eight migrants die near
  the Canary Islands; the UK benefits portal is down after a cyber incident;
  the EU budget summit ends without a deal.
- **Asia and Oceania:** Malinin's 114.81 short-programme record; Bangladesh
  party clashes; Indonesia ends the search for 14 miners; New Zealand's
  coalition falls to 65 seats; a school blast in Kunar; China's first foreign
  astronaut; Trump tariffs; an Indian cyber-fraud raid; the Mecca pact;
  Sheikh Hasina's return plan.
- **Americas:** Canada's Supreme Court upholds Quebec's symbols ban;
  Thanksgiving storms cut power to 260,000; Macy's parade is postponed;
  Mexico complains over DEA tip lines; Colombia ends a hostage siege; a Peru
  helicopter crash; floods in Peru and Ecuador; Venezuela repeals its
  opposition ban; Puerto Rico protests; a campaign to expel Canada's US
  ambassador.
- **Africa and the Middle East:** an Israeli strike on a Gaza clinic kills
  two MSF staff; Israel kills four in Gaza; Iran's readiness warning; Houthi
  attacks condemned; Yemen's hunger crisis; the Netanyahu decision; a Cairo
  tanker fire kills 31; Uganda's mRNA Ebola trial; elephants kill a Swiss
  tourist in Cameroon; sinking African cities.
- **Also:** OpenAI countersues Apple; the chess opening draw; Fofana booed;
  CIA documents; a Swedish ADHD clinic; AI bots and UK restaurants.

## Run

```sh
python main.py
MAKEFUN_OUTPUT_DIR=out python main.py
```

No dependencies and no network are needed: the program only copies the PNG,
so both runs produce identical bytes.

## Image

Drawn from scratch with Pillow at 2× and downsampled to 1024×1024. The drawing
script is kept outside this entry; the committed PNG is the deliverable.

## Licence

MIT. See [LICENSE](LICENSE). The image is my own work.
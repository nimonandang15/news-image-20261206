# The World in One Day — Sunday 6 December 2026

My entry for [Sum up 6 December's world news in one image](https://make.fun/c/news-image-20261206) on make.fun.

One broadsheet page for Sunday 6 December 2026, drawn from scratch by
`main.py` with PIL: three leads — the firing-squad execution of Fort Hood
gunman Nidal Hasan, the Fujian tunnel truck fire that killed 26, and the
storming of the Reko Diq mine in Balochistan — plus a 17-brief grid grouped
by region (Americas, Europe, Middle East, Asia-Pacific, Markets & Money)
and a UTC timeline strip. Twenty stories in all, each one dated 5–6
December 2026 and checked against multiple sources.

`main.py` runs on Python 3.13. It draws the poster deterministically
(the same bytes on every run) and writes it to `/output/entry.png`;
with no PIL available it copies the pre-rendered `entry.png` shipped in
this repository instead. No network at run time.

To reproduce it:

```console
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/nimonandang15/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/nimonandang15/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

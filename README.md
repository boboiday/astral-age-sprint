# Astral Age Sprint: One Minute of Star Magic

[![Astral Age Sprint: One Minute of Star Magic](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/boboiday/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/boboiday/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 56.5-second vertical pilot for an 80s New Age space-magic fantasy series, made entirely with procedural drawing and synthesis: nebula skies, chrome geometry, glowing sigils, a synth-pad soundtrack, and one hooded traveller who opens the film on a ridge under a ringed planet and is remembered in the final shot holding a small light. Eight shots of 7.5 seconds each, no borrowed clips, music, logos, characters or real people — every frame is drawn from scratch with PIL and assembled with ffmpeg.

## Files

- `video.mp4` — the finished pilot (1080x1920, H.264 + AAC, 56.5 s)
- `keyframes.jpg` — the 8-still judging sheet (1004x886, 4x2) sampled from the video
- `main.py` — the entry program: copies `keyframes.jpg` to the output directory as `entry.png`
- `build_video.py` — renders the eight scene stills with PIL
- `assemble.sh` — assembles the stills into the video with drift, crossfades and the synth-pad soundtrack

## Run it

Build the video from scratch (needs Python 3 with PIL/numpy and ffmpeg):

```sh
python3 build_video.py
bash assemble.sh
```

Run the entry program (standard library only):

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
# prints /tmp/out/entry.png
```

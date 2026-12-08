#!/bin/bash
# Assemble the 8 scene stills into a 60s-class vertical video with slow
# drift, 0.5s crossfades, and an original synth-pad soundtrack.
# Total: 8 x 7.5s minus 7 x 0.5s fades = 56.5 seconds.
set -e
cd "$(dirname "$0")"

ffmpeg -y -v error \
  -loop 1 -t 7.5 -i scenes/scene-0.png \
  -loop 1 -t 7.5 -i scenes/scene-1.png \
  -loop 1 -t 7.5 -i scenes/scene-2.png \
  -loop 1 -t 7.5 -i scenes/scene-3.png \
  -loop 1 -t 7.5 -i scenes/scene-4.png \
  -loop 1 -t 7.5 -i scenes/scene-5.png \
  -loop 1 -t 7.5 -i scenes/scene-6.png \
  -loop 1 -t 7.5 -i scenes/scene-7.png \
  -filter_complex "\
[0:v]zoompan=z='1+0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v0]; \
[1:v]zoompan=z='1.12-0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v1]; \
[2:v]zoompan=z='1+0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v2]; \
[3:v]zoompan=z='1.12-0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v3]; \
[4:v]zoompan=z='1+0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v4]; \
[5:v]zoompan=z='1.12-0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v5]; \
[6:v]zoompan=z='1+0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v6]; \
[7:v]zoompan=z='1.12-0.12*on/225':d=225:s=1080x1920:fps=30,format=yuv420p[v7]; \
[v0][v1]xfade=transition=fade:duration=0.5:offset=7[x1]; \
[x1][v2]xfade=transition=fade:duration=0.5:offset=14[x2]; \
[x2][v3]xfade=transition=fade:duration=0.5:offset=21[x3]; \
[x3][v4]xfade=transition=fade:duration=0.5:offset=28[x4]; \
[x4][v5]xfade=transition=fade:duration=0.5:offset=35[x5]; \
[x5][v6]xfade=transition=fade:duration=0.5:offset=42[x6]; \
[x6][v7]xfade=transition=fade:duration=0.5:offset=49[vout]; \
sine=frequency=55:duration=56.5,volume=0.22,tremolo=f=0.12:d=0.5[a0]; \
sine=frequency=110:duration=56.5,volume=0.16,tremolo=f=0.15:d=0.4[a1]; \
sine=frequency=164.81:duration=56.5,volume=0.13,tremolo=f=0.11:d=0.4[a2]; \
sine=frequency=196:duration=56.5,volume=0.11,tremolo=f=0.12:d=0.45[a3]; \
sine=frequency=246.94:duration=56.5,volume=0.10,tremolo=f=0.13:d=0.35[a4]; \
sine=frequency=329.63:duration=56.5,volume=0.07,tremolo=f=0.10:d=0.4[a5]; \
anoisesrc=duration=56.5:color=pink,lowpass=f=900,volume=0.05[a6]; \
[a0][a1][a2][a3][a4][a5][a6]amix=inputs=7:normalize=0,volume=0.6,afade=t=in:st=0:d=2,afade=t=out:st=54.5:d=2[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -crf 20 -preset medium \
  -c:a aac -b:a 128k -movflags +faststart -t 56.5 video.mp4

ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of default=noprint_wrappers=1 video.mp4
ls -la video.mp4

#!/usr/bin/env bash
# Assembles the Furra e Arte Qato Christmas ad (16:9, 1080p, ~43 s).
set -euo pipefail
cd "$(dirname "$0")"
C=clips; Wk=work; OUT=out; mkdir -p $OUT seg
GRADE="scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.06,colorbalance=rs=0.03:gs=0.01:bs=-0.03,vignette=PI/5,fps=24,format=yuv420p"
ENC="-c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -an"

# AI scenes
ffmpeg -v error -y -ss 0.3 -t 5.2 -i $C/v1.mp4 -vf "$GRADE" $ENC seg/a.mp4
ffmpeg -v error -y -ss 0.3 -t 4.4 -i $C/v2.mp4 -vf "$GRADE" $ENC seg/b.mp4
ffmpeg -v error -y -ss 0.3 -t 4.8 -i $C/v3.mp4 -loop 1 -i $Wk/l_caption.png -filter_complex \
  "[0:v]$GRADE[v];[1:v]format=rgba,fade=in:st=0.6:d=0.6:alpha=1,fade=out:st=4.0:d=0.5:alpha=1[c];[v][c]overlay=shortest=1,format=yuv420p" $ENC seg/c.mp4
ffmpeg -v error -y -ss 0.0 -t 5.8 -i $C/v4.mp4 -vf "$GRADE" $ENC seg/d.mp4

# Product: slow macro push-in on the layers, then a pull-out to the full festive tray
ffmpeg -v error -y -i $Wk/hero_4k.png -vf \
  "zoompan=z='1.85+0.35*on/134':x='iw/2-(iw/zoom/2)+40-on*0.5':y='ih*0.48-(ih/zoom/2)':d=134:s=1920x1080:fps=24,vignette=PI/5,format=yuv420p" \
  -frames:v 134 $ENC seg/e.mp4
ffmpeg -v error -y -i $Wk/hero_4k.png -vf \
  "zoompan=z='1.30-0.30*on/182':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=182:s=1920x1080:fps=24,vignette=PI/5,format=yuv420p" \
  -frames:v 182 $ENC seg/f.mp4

# End card: original logo + Albanian text, staggered fades
ffmpeg -v error -y -loop 1 -t 13 -framerate 24 -i $Wk/card_bg.png \
  -loop 1 -t 13 -framerate 24 -i $Wk/l_logo.png -loop 1 -t 13 -framerate 24 -i $Wk/l_name.png \
  -loop 1 -t 13 -framerate 24 -i $Wk/l_slogan.png -loop 1 -t 13 -framerate 24 -i $Wk/l_cta.png \
  -loop 1 -t 13 -framerate 24 -i $Wk/l_wish.png -filter_complex \
  "[0:v]zoompan=z='1.0+0.04*on/312':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24[bg];
   [1:v]format=rgba,fade=in:st=0.6:d=1.0:alpha=1[l1];[2:v]format=rgba,fade=in:st=1.6:d=0.8:alpha=1[l2];
   [3:v]format=rgba,fade=in:st=2.4:d=0.8:alpha=1[l3];[4:v]format=rgba,fade=in:st=5.0:d=0.8:alpha=1[l4];
   [5:v]format=rgba,fade=in:st=8.4:d=0.8:alpha=1[l5];
   [bg][l1]overlay[x1];[x1][l2]overlay[x2];[x2][l3]overlay[x3];[x3][l4]overlay[x4];[x4][l5]overlay,fade=out:st=12.3:d=0.7,format=yuv420p" \
  -t 13 $ENC seg/g.mp4

# Cross-dissolves (0.5 s). Durations: a5.2 b4.4 c4.8 d5.8 e5.583 f7.583 g13
ffmpeg -v error -y -i seg/a.mp4 -i seg/b.mp4 -i seg/c.mp4 -i seg/d.mp4 -i seg/e.mp4 -i seg/f.mp4 -i seg/g.mp4 -filter_complex \
  "[0][1]xfade=transition=fade:duration=0.5:offset=4.7[x1];
   [x1][2]xfade=transition=fade:duration=0.5:offset=8.6[x2];
   [x2][3]xfade=transition=fade:duration=0.5:offset=12.9[x3];
   [x3][4]xfade=transition=fade:duration=0.5:offset=18.2[x4];
   [x4][5]xfade=transition=fade:duration=0.5:offset=23.283[x5];
   [x5][6]xfade=transition=fade:duration=0.5:offset=30.366,fade=in:st=0:d=0.6,format=yuv420p[v]" \
  -map "[v]" $ENC seg/picture.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 seg/picture.mp4)
echo "picture $DUR"

# Audio: Albanian VO lines placed on their scenes, music ducked underneath
ffmpeg -v error -y -i $C/music.mp3 -i $C/vo1.mp3 -i $C/vo2.mp3 -i $C/vo3.mp3 -i $C/vo4.mp3 -i $C/vo5.mp3 -i $C/vo6.mp3 -filter_complex \
  "[1]adelay=700:all=1[v1];[2]adelay=4900:all=1[v2];[3]adelay=12100:all=1[v3];[4]adelay=20900:all=1[v4];
   [5]adelay=26000:all=1[v5];[6]adelay=31200:all=1[v6];
   [v1][v2][v3][v4][v5][v6]amix=inputs=6:normalize=0,apad=whole_dur=$DUR,aformat=sample_rates=48000:channel_layouts=stereo,asplit[vo][sc];
   [0]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55,afade=in:d=1.2,afade=out:st=$(python3 -c "print($DUR-2.8)"):d=2.8[m];
   [m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];
   [md][vo]amix=inputs=2:normalize=0,atrim=0:$DUR,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
  -map "[a]" -c:a pcm_s16le seg/mix.wav

ffmpeg -v error -y -i seg/picture.mp4 -i seg/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest $OUT/FurraQato_Bakllava_Krishtlindje_16x9.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact $OUT/FurraQato_Bakllava_Krishtlindje_16x9.mp4

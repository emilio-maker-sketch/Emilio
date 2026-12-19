#!/usr/bin/env bash
# Round-2 edit of the Furra e Arte Qato Christmas ad (16:9, 1080p, ~42 s).
# Cold-open hook, tighter pacing, push-ins on every shot, match dissolves,
# serving close-up, light sweeps, fake depth of field, synced SFX, ducked music.
set -euo pipefail
cd "$(dirname "$0")"
C=clips; Wk=work; S=sfx; OUT=out; mkdir -p $OUT seg2
COL="eq=contrast=1.05:saturation=1.08:gamma=0.98,colorbalance=rs=0.04:gs=0.015:bs=-0.04:rh=0.02:bh=-0.03,vignette=PI/5,format=yuv420p"
ENC="-threads 4 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -an"
# slow push-in for a clip of duration $1 (4% over the shot)
push(){ echo "scale=2880:1620:flags=lanczos,zoompan=z='1+0.045*in/($1*24)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24"; }

# H  cold open: golden macro of the layers, quick push-in with a light glint (2.4 s)
ffmpeg -v error -y -i $Wk/hero_4k.png -loop 1 -framerate 24 -i $Wk/sweep.png -filter_complex \
  "[0]zoompan=z='2.25+0.45*on/58':x='iw*0.40-(iw/zoom/2)':y='ih*0.55-(ih/zoom/2)':d=58:s=1920x1080:fps=24[z];
   [z][1]overlay=x='-2300+t*1100':y=0:shortest=1,$COL" -frames:v 58 $ENC seg2/h.mp4
# A  Christmas home, speed ramp: real time, then 1.6x (3.6 s)
ffmpeg -v error -y -ss 0.3 -i $C/v1.mp4 -vf \
  "setpts='if(lt(T,2),PTS,(2+(T-2)/1.6)/TB)',$(push 3.6),$COL" -t 3.6 $ENC seg2/a.mp4
# B  kneading (3.2 s)
ffmpeg -v error -y -ss 0.4 -t 3.2 -i $C/v2.mp4 -vf "$(push 3.2),$COL" $ENC seg2/b.mp4
# C  rolling the sheet by hand + caption (3.8 s)
ffmpeg -v error -y -ss 0.6 -t 3.8 -i $C/v3.mp4 -loop 1 -i $Wk/l_caption.png -filter_complex \
  "[0:v]$(push 3.8),$COL[v];[1:v]format=rgba,fade=in:st=0.4:d=0.5:alpha=1,fade=out:st=3.2:d=0.5:alpha=1[c];[v][c]overlay=shortest=1,format=yuv420p" $ENC seg2/c.mp4
# D  walnuts, then a sheet laid in the round tray (4.4 s)
ffmpeg -v error -y -ss 0.0 -t 4.4 -i $C/v4.mp4 -vf "$(push 4.4),$COL" $ENC seg2/d.mp4
# E  baked tray macro: drift across the layers and walnuts (4.0 s)
ffmpeg -v error -y -i $Wk/hero_4k.png -vf \
  "zoompan=z='1.95+0.20*on/96':x='iw*0.62-(iw/zoom/2)-on*1.2':y='ih*0.45-(ih/zoom/2)':d=96:s=1920x1080:fps=24,$COL" -frames:v 96 $ENC seg2/e.mp4
# F  serving close-up: a piece lifted, syrup and walnut filling (4.6 s)
ffmpeg -v error -y -ss 1.4 -t 4.6 -i $C/v6_serve.mp4 -vf \
  "scale=1920:-2:flags=lanczos,crop=1920:1080,$(push 4.6),$COL" $ENC seg2/f.mp4
# G  wide festive tray, pull-out with shallow depth of field and syrup glint (5.4 s)
ffmpeg -v error -y -i $Wk/hero_4k.png -loop 1 -framerate 24 -i $Wk/dof_mask.png -loop 1 -framerate 24 -i $Wk/sweep.png -filter_complex \
  "[0]zoompan=z='1.32-0.30*on/130':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=130:s=1920x1080:fps=24,split[s][s2];
   [s2]boxblur=10:2[bl];[1]format=gray,scale=1920:1080[m];[bl][m]alphamerge[bm];[s][bm]overlay=shortest=1[dof];
   [dof][2]overlay=x='-2500+t*480':y=0:shortest=1,$COL" -frames:v 130 $ENC seg2/g.mp4
# K  end card: original logo + Albanian text, reveals timed to the closing line (15 s)
ffmpeg -v error -y -loop 1 -t 15 -framerate 24 -i $Wk/card_bg.png \
  -loop 1 -t 15 -framerate 24 -i $Wk/l_logo.png -loop 1 -t 15 -framerate 24 -i $Wk/l_name.png \
  -loop 1 -t 15 -framerate 24 -i $Wk/l_slogan.png -loop 1 -t 15 -framerate 24 -i $Wk/l_cta.png \
  -loop 1 -t 15 -framerate 24 -i $Wk/l_wish.png -filter_complex \
  "[0:v]zoompan=z='1.0+0.05*on/360':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24[bg];
   [1:v]format=rgba,fade=in:st=0.6:d=1.2:alpha=1[l1];[2:v]format=rgba,fade=in:st=3.0:d=0.8:alpha=1[l2];
   [3:v]format=rgba,fade=in:st=5.2:d=0.8:alpha=1[l3];[4:v]format=rgba,fade=in:st=8.7:d=0.8:alpha=1[l4];
   [5:v]format=rgba,fade=in:st=12.4:d=0.8:alpha=1[l5];
   [bg][l1]overlay[x1];[x1][l2]overlay[x2];[x2][l3]overlay[x3];[x3][l4]overlay[x4];[x4][l5]overlay,fade=out:st=14.3:d=0.7,format=yuv420p" \
  -t 15 $ENC seg2/k.mp4

# Transitions. Durations H2.4 A3.6 B3.2 C3.8 D4.4 E4.0 F4.6 G5.4 K15
#  H>A 0.3 fade (whoosh) | A>B 0.2 quick cut | B>C 0.4 | C>D 0.6 round sheet -> round tray
#  D>E 0.8 match-dissolve raw tray -> baked tray | E>F 0.4 | F>G 0.5 | G>K 0.8
ffmpeg -v error -y -i seg2/h.mp4 -i seg2/a.mp4 -i seg2/b.mp4 -i seg2/c.mp4 -i seg2/d.mp4 -i seg2/e.mp4 -i seg2/f.mp4 -i seg2/g.mp4 -i seg2/k.mp4 -filter_complex \
  "[0][1]xfade=transition=fade:duration=0.3:offset=2.1[x1];
   [x1][2]xfade=transition=fade:duration=0.2:offset=5.5[x2];
   [x2][3]xfade=transition=fade:duration=0.4:offset=8.3[x3];
   [x3][4]xfade=transition=fade:duration=0.6:offset=11.5[x4];
   [x4][5]xfade=transition=dissolve:duration=0.8:offset=15.1[x5];
   [x5][6]xfade=transition=fade:duration=0.4:offset=18.7[x6];
   [x6][7]xfade=transition=fade:duration=0.5:offset=22.8[x7];
   [x7][8]xfade=transition=fade:duration=0.8:offset=27.4,fade=in:st=0:d=0.4,format=yuv420p[v]" \
  -map "[v]" $ENC seg2/picture.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 seg2/picture.mp4)
echo "picture $DUR"

# Audio: VO lines on their scenes; SFX synced to picture; music ducked under VO; -14 LUFS
ffmpeg -v error -y -i $C/music.mp3 \
  -i $C/vo1.mp3 -i $C/vo2.mp3 -i $C/vo3.mp3 -i $C/vo4.mp3 -i $C/vo5.mp3 -i $C/vo6_fixed.mp3 \
  -i $S/shimmer.mp3 -i $S/whoosh.mp3 -i $S/fire.mp3 -i $S/knead.mp3 -i $S/rollpin.mp3 \
  -i $S/sprinkle.mp3 -i $S/paper.mp3 -i $S/cut.mp3 -i $S/shimmer.mp3 -i $S/whoosh.mp3 -i $S/sprinkle.mp3 -filter_complex \
  "[1]adelay=500:all=1[v1];[2]adelay=4600:all=1[v2];[3]adelay=11600:all=1[v3];[4]adelay=20200:all=1[v4];
   [5]adelay=25400:all=1[v5];[6]adelay=30600:all=1[v6];
   [v1][v2][v3][v4][v5][v6]amix=inputs=6:normalize=0,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=$DUR,asplit[vo][sc];
   [7]atrim=0:3,afade=out:st=2:d=1,volume=0.30[s1];
   [8]volume=0.35,adelay=1750:all=1[s2];
   [9]atrim=0:4.2,afade=in:d=0.6,afade=out:st=3.4:d=0.8,volume=0.30,adelay=2100:all=1[s3];
   [10]atrim=1:4.4,afade=in:d=0.2,afade=out:st=2.9:d=0.5,volume=0.55,adelay=5500:all=1[s4];
   [11]atrim=0:3.9,afade=in:d=0.3,afade=out:st=3.3:d=0.6,volume=0.45,adelay=8300:all=1[s5];
   [12]volume=0.40,adelay=11850:all=1[s6];
   [17]volume=0.30,adelay=12700:all=1[s6b];
   [13]atrim=0:1.6,afade=in:d=0.2,afade=out:st=1.1:d=0.5,volume=0.35,adelay=14000:all=1[s7];
   [14]volume=0.50,adelay=19250:all=1[s8];
   [16]volume=0.20,adelay=14950:all=1[s9];
   [15]atrim=0:4,afade=out:st=2.5:d=1.5,volume=0.28,adelay=27900:all=1[s10];
   [s1][s2][s3][s4][s5][s6][s6b][s7][s8][s9][s10]amix=inputs=11:normalize=0,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=$DUR[fx];
   [0]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55,afade=in:d=1.0,afade=out:st=$(python3 -c "print($DUR-3.0)"):d=3.0[m];
   [m][sc]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=650[md];
   [md][fx][vo]amix=inputs=3:normalize=0,atrim=0:$DUR,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
  -map "[a]" -c:a pcm_s16le seg2/mix.wav

ffmpeg -v error -y -i seg2/picture.mp4 -i seg2/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest $OUT/FurraQato_Bakllava_Krishtlindje_16x9_v2.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact $OUT/FurraQato_Bakllava_Krishtlindje_16x9_v2.mp4

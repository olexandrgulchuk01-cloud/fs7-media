#!/bin/bash
# fxmix.sh DIR T_HOOK T_MID MIDX MIDY T_GIVE
D=$1; E=/home/claude/el
cd /home/claude/$D && ffmpeg -v error -y -i final.mp4 -i $E/fx_shock_soft.mp4 -i $E/fx_shock_soft.mp4 -i $E/fx_sparks_soft.mp4 -filter_complex "
[1:v]trim=0:1.6,setpts=PTS-STARTPTS,format=gbrp,setpts=PTS+$2/TB[a];
[2:v]trim=0:1.6,setpts=PTS-STARTPTS,scale=486:864,pad=1080:1920:$4:$5:black,format=gbrp,setpts=PTS+$3/TB[b];
[3:v]trim=0:2.0,setpts=PTS-STARTPTS,fade=t=out:st=1.4:d=0.6,format=gbrp,setpts=PTS+$6/TB[c];
[0:v]format=gbrp[base];[base][a]blend=all_mode=screen:shortest=0:eof_action=pass[v1];[v1][b]blend=all_mode=screen:shortest=0:eof_action=pass[v2];[v2][c]blend=all_mode=screen:shortest=0:eof_action=pass,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset veryfast -r 30 -c:a copy fx.mp4

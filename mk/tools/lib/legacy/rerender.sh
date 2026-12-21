set -e
for v in $VIDS; do cd /home/claude/$v; rm -f video.mp4; python3 render.py > render.log 2>&1
 ffmpeg -v error -y -i video.mp4 -i voice.mp3 -i music.wav -i sfx.wav -filter_complex "[1:a]apad[v];[2:a]volume=0.4[m];[3:a]volume=0.7[s];[v][m][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest final.mp4
 if [ $v != v14 ] && [ $v != v15 ] && [ $v != v16 ] && [ $v != v17 ] && [ $v != v18 ] && [ $v != v19 ] && [ $v != v20 ] && [ $v != v21 ] && [ $v != v22 ] && [ $v != v23 ] && [ $v != v24 ] && [ $v != v25 ] && [ $v != v26 ] && [ $v != v27 ] && [ $v != v28 ] && [ $v != v29 ] && [ $v != v30 ] && [ $v != v31 ] && [ $v != v32 ] && [ $v != v33 ] && [ $v != v34 ]; then C=$(python3 -c "import json;print(json.load(open('timing.json'))['L'][-1])"); E=$(python3 -c "print($C-0.3)")
  ffmpeg -v error -y -i final.mp4 -t $C -vf "fade=t=out:st=$E:d=0.3" -af "afade=t=out:st=$E:d=0.3" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 44100 -ac 2 cut.mp4
  ffmpeg -v error -y -i cut.mp4 -i ../outro/outro.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k final_tt.mp4; fi
 echo done $v
done

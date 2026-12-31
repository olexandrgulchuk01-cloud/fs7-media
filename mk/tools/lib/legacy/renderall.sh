set -e
mix(){ ffmpeg -v error -y -i video.mp4 -i voice.mp3 -i music.wav -i sfx.wav -filter_complex "[1:a]apad[v];[2:a]volume=0.4[m];[3:a]volume=0.7[s];[v][m][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$1"; }
cd /home/claude/v3 && python3 sfx.py && python3 render.py && mix "out/Test 3 Systema zhyvi rukhy.mp4" && echo v3done
cd /home/claude/v4 && python3 sfx.py && python3 render.py && mix "out/Test 4 Eksperyment avatar.mp4" && echo v4done
cd /home/claude/v5 && python3 sfx.py && python3 render.py && mix "out/Test 5 Tryuk Claude skil.mp4" && echo v5done

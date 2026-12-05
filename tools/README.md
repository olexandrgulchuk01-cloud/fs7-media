# Монтаж коротких роликів FS7

1. git clone https://github.com/olexandrgulchuk01-cloud/fs7-media ; cd fs7-media/tools
2. Скопіюй short_template.py у shortN.py, заміни DUR, SC (кадри й час), SUBS (субтитри за таймінгом озвучки), HL (слова жовтим), блок звуків і криву музики mus *=.
3. Таймінг озвучки: ffmpeg -i v.mp3 -af silencedetect=n=-35dB:d=0.25 -f null -
4. Тест: WORK=/home/claude/work FRAMES=<папка кадрів> VOICE=<mp3> python3 shortN.py test → t5.jpg у WORK. Потім без test — повний рендер.
5. Стиснути: ffmpeg -i X.mp4 -c:v libx264 -preset veryfast -crf 22 -maxrate 9M -bufsize 18M -c:a copy -movflags +faststart out.mp4
6. Покласти в shorts/sNN.mp4 + обкладинку sNN.jpg, git push; у Metricool media = https://raw.githubusercontent.com/olexandrgulchuk01-cloud/fs7-media/main/shorts/sNN.mp4

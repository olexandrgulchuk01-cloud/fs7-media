#!/usr/bin/env python3
"""Шорт FS7 від готової папки до публікації — однією командою.

    python3 fs7/shorts/make_short.py "<папка ролика>" --n 31 \
        --date 2026-12-25T13:30 --hook "Гачок одним реченням." --question "Питання до глядача?" \
        --tags "#вдячність #люди" --tiktok "Назва для TikTok" --youtube "Назва для YouTube"

Що робить:
  1. готує ~/FS7-machine (ffmpeg і шрифт), якщо їх ще немає — нічого наявного не чіпає;
  2. check_short.py — перевіряє кадри, озвучку, текст;
  3. machine/render_short.py — монтаж (таймінг whisper або за паузами, сцени, субтитри, звук, обкладинка);
  4. check_short.py --video — перевіряє готове відео;
  5. з --n: кладе відео й обкладинку в shorts/sNN.mp4/.jpg цього репозиторію, git push;
  6. пише <папка>/metricool.json — готовий пост для createScheduledPost (Instagram Reel, TikTok, YouTube Short).

Ключі: --force (перезаписати відео), --dry (лише план таймінгу), --no-push.
"""
import os, sys, json, shutil, subprocess, argparse, re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
MHOME = os.path.expanduser('~/FS7-machine')
BASE_TAGS = '#сенсжиття #психологія #мудрість #життя #думки #українською #fs7studio'
RAW = 'https://raw.githubusercontent.com/olexandrgulchuk01-cloud/fs7-media/main/shorts/'


def run(cmd, **kw):
    print('$', ' '.join(cmd)); return subprocess.run(cmd, **kw)


def prepare_machine():
    for d in ('bin', 'fonts', 'tmp'):
        os.makedirs(os.path.join(MHOME, d), exist_ok=True)
    ff = os.path.join(MHOME, 'bin', 'ffmpeg')
    if not os.path.exists(ff):
        sysff = shutil.which('ffmpeg')
        if not sysff: sys.exit('Немає ffmpeg: встанови його (brew install ffmpeg / apt install ffmpeg)')
        os.symlink(sysff, ff)
    fnt = os.path.join(MHOME, 'fonts', 'InterDisplay-Bold.otf')
    if not os.path.exists(fnt):
        shutil.copy(os.path.join(HERE, 'fonts', 'InterDisplay-Bold.otf'), fnt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--n', type=int, help='номер шорта для shorts/sNN')
    ap.add_argument('--date', help='YYYY-MM-DDTHH:MM, час Києва')
    ap.add_argument('--hook'); ap.add_argument('--question')
    ap.add_argument('--tags', default=''); ap.add_argument('--tiktok'); ap.add_argument('--youtube')
    ap.add_argument('--force', action='store_true'); ap.add_argument('--dry', action='store_true')
    ap.add_argument('--no-push', action='store_true')
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    name = re.sub(r'\s+', ' ', os.path.basename(folder)).strip()

    prepare_machine()
    py = sys.executable
    if run([py, os.path.join(HERE, 'check_short.py'), folder]).returncode: sys.exit('Виправ вхідні файли.')
    cmd = [py, os.path.join(HERE, 'machine', 'render_short.py'), folder]
    if a.force: cmd.append('--force')
    if a.dry: cmd.append('--dry')
    if run(cmd).returncode: sys.exit('Монтаж не вдався.')
    if a.dry: return
    if run([py, os.path.join(HERE, 'check_short.py'), folder, '--video']).returncode: sys.exit('Відео не пройшло перевірку.')

    mp4 = os.path.join(folder, 'відео', name + '.mp4'); jpg = mp4[:-4] + '.jpg'
    if a.n:
        s = f's{a.n:02d}'
        shutil.copy(mp4, os.path.join(REPO, 'shorts', s + '.mp4'))
        shutil.copy(jpg, os.path.join(REPO, 'shorts', s + '.jpg'))
        if not a.no_push:
            g = lambda *x: run(['git', '-C', REPO, *x], check=True)
            g('pull', '-q', '--rebase', 'origin', 'main')
            g('add', f'shorts/{s}.mp4', f'shorts/{s}.jpg')
            g('commit', '-qm', f'{s} {name}')
            g('-c', 'push.negotiate=true', 'push', '-q')
        if a.date:
            post = {
                'blogId': '7479953', 'date': a.date + ':00+02:00',
                'info': {
                    'autoPublish': True, 'draft': False,
                    'media': [RAW + s + '.mp4'], 'videoThumbnailUrl': RAW + s + '.jpg',
                    'providers': [{'network': 'instagram'}, {'network': 'tiktok'}, {'network': 'youtube'}],
                    'publicationDate': {'dateTime': a.date + ':00', 'timezone': 'Europe/Kiev'},
                    'text': f"{a.hook}\n\n{a.question} 👇\n\n{BASE_TAGS} {a.tags}".strip(),
                    'instagramData': {'type': 'REEL', 'isAiGenerated': True},
                    'tiktokData': {'title': a.tiktok or name, 'isAigc': True},
                    'youtubeData': {'title': (a.youtube or a.hook or name) + ' #shorts', 'type': 'short',
                                    'privacy': 'public', 'madeForKids': False, 'isAiGeneratedContent': True}}}
            out = os.path.join(folder, 'metricool.json')
            json.dump(post, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('Пост для Metricool:', out)
    print('ГОТОВО:', mp4)


if __name__ == '__main__':
    main()

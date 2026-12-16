#!/bin/bash
# Истински пръст в Safari на iPhone (симулатор): gesture.sh <папка на сайта> [страница]
# Записва видео + дневник на всеки кадър (скрол, мястото на сцената, размерите). Резултат: ./get.sh <номер>
set -e
DIR="$1"; PAGE="${2:-index.html}"; TAG="ge-$(date +%m%d-%H%M%S)"; R=inikolov-so/site-qa
KEY="${SITE_QA_KEY:-$HOME/.config/site-qa/key}"; [ -s "$KEY" ] || { echo "Няма ключ $KEY"; exit 1; }
T=$(mktemp -d); tar czf "$T/site.tgz" --exclude=.vercel --exclude='primeri/*.mp4' --exclude='primeri/l/*.mp4' --exclude=cache -C "$DIR" .
openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -md sha256 -salt -pass file:"$KEY" -in "$T/site.tgz" -out "$T/site.tgz.enc"
gh release create "$TAG" "$T/site.tgz.enc" -R $R -n "шифрован пакет за проверка" -t "$TAG" --latest=false >/dev/null; rm -rf "$T"
gh workflow run ios-gesture.yml -R $R --ref "${REF:-main}" -f bundle="$TAG" -f page="$PAGE"; sleep 6
echo "$TAG"; gh run list -R $R -w ios-gesture -L 1 --json databaseId -q '.[0].databaseId'

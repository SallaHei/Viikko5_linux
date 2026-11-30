#!/bin/bash
set -euo pipefail

REPO="/home/ubuntu/Viikko5_linux"
APP="/opt/viikko5"
BRANCH="main"

echo "Haetaan uusin versio GitHubista..."
git -C "$REPO" fetch origin "$BRANCH"
git -C "$REPO" reset --hard "origin/$BRANCH"

COMMIT=$(git -C "$REPO" rev-parse HEAD)

echo "Päivitetään sovellustiedostot..."
rsync -a --delete \
    --exclude='.git/' \
    --exclude='.env' \
    --exclude='venv/' \
    --exclude='__pycache__/' \
    --exclude='.pytest_cache/' \
    --exclude='.ruff_cache/' \
    "$REPO/" "$APP/"

chown -R viikko5:viikko5 "$APP"
echo "Päivitetään palvelinasetukset..."
install -D -o root -g root -m 644 "$APP/viikko5.service" /etc/systemd/system/viikko5.service
install -D -o root -g root -m 644 "$APP/nginx-viikko5.conf" /etc/nginx/snippets/viikko5.conf
systemctl daemon-reload

echo "Asennetaan riippuvuudet..."
sudo -u viikko5 "$APP/venv/bin/pip" install -r "$APP/requirements.txt"

echo "Päivitetään commit-tunniste..."
if grep -q '^GIT_COMMIT_SHA=' /etc/viikko5.env; then
    sed -i "s/^GIT_COMMIT_SHA=.*/GIT_COMMIT_SHA=$COMMIT/" /etc/viikko5.env
else
    echo "GIT_COMMIT_SHA=$COMMIT" >> /etc/viikko5.env
fi

echo "Tarkistetaan Nginx..."
nginx -t
systemctl reload nginx

echo "Käynnistetään Viikko 5..."
systemctl restart viikko5

echo "Tarkistetaan sovelluksen toiminta..."

for i in {1..15}; do
    if HEALTH=$(curl --fail --silent http://127.0.0.1:8001/health); then
        if echo "$HEALTH" | grep -q "\"commit\":\"$COMMIT\""; then
            echo "$HEALTH"
            echo "Käyttöönotto onnistui: $COMMIT"
            exit 0
        fi
    fi

    echo "Palvelu ei ole vielä valmis, odotetaan..."
    sleep 2
done

echo "Terveystarkistus epäonnistui!"
exit 1

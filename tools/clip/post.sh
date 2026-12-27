#!/usr/bin/env bash
# usage: post.sh <clip.mp4> "<title>" "<description>" [accountId]
# Uploads to Zernio, posts to YouTube Shorts scheduled 3 min ahead (never publishNow),
# logs to clip-state/posted.csv (tracked in git) and posts/ (local).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT"
ENVKEY="${ZERNIO_API_KEY:-}"; set -a; . ./.env; set +a
case "$ZERNIO_API_KEY" in ""|*your*|*YOUR*|*placeholder*|*xxx*) ZERNIO_API_KEY="$ENVKEY";; esac
[ -n "$ZERNIO_API_KEY" ] || { echo "no ZERNIO_API_KEY"; exit 1; }
VID="$1"; TITLE="$2"; DESC="${3:-$2}"; ACC="${4:-6b071aeb26282efeda4b5a36}"
API=https://zernio.com/api/v1; AUTH="Authorization: Bearer $ZERNIO_API_KEY"
SLUG=$(basename "$VID" .mp4); TMP=$(mktemp -d)
ffmpeg -v error -y -i "$VID" -frames:v 1 -q:v 2 "$TMP/thumb.jpg"
presign(){ curl -sSf -X POST "$API/media/presign" -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"filename\":\"$1\",\"contentType\":\"$2\"}"; }
V=$(presign "$SLUG.mp4" video/mp4); T=$(presign "$SLUG.jpg" image/jpeg)
VU=$(jq -r .uploadUrl <<<"$V"); VP=$(jq -r .publicUrl <<<"$V")
TU=$(jq -r .uploadUrl <<<"$T"); TP=$(jq -r .publicUrl <<<"$T")
curl -sSf -X PUT "$VU" -H "Content-Type: video/mp4" -T "$VID" -o /dev/null
curl -sSf -X PUT "$TU" -H "Content-Type: image/jpeg" -T "$TMP/thumb.jpg" -o /dev/null
for u in "$VP" "$TP"; do c=$(curl -s -o /dev/null -w '%{http_code}' -I "$u"); [ "$c" = 200 ] || { echo "upload check failed $c $u"; exit 1; }; done
WHEN=$(date -u -d "+3 minutes" +%Y-%m-%dT%H:%M:%SZ)
BODY=$(jq -n --arg c "$DESC" --arg v "$VP" --arg t "$TP" --arg a "$ACC" --arg ti "$TITLE" --arg w "$WHEN" '{
  content:$c, mediaItems:[{url:$v,type:"video",thumbnail:$t}],
  platforms:[{platform:"youtube",accountId:$a,platformSpecificData:{title:$ti,visibility:"public",categoryId:"20",madeForKids:false}}],
  scheduledFor:$w}')
R=$(curl -sS -X POST "$API/posts" -H "$AUTH" -H "Content-Type: application/json" -d "$BODY")
PID=$(jq -r '.post._id // .post.id // ._id // .id // empty' <<<"$R")
[ -n "$PID" ] || { echo "post failed: $R"; exit 1; }
mkdir -p posts; echo "$R" > "posts/$(date -u +%F)-$SLUG.json"
echo "$(date -u +%FT%TZ),$SLUG,$PID,$WHEN,\"${TITLE//\"/\'}\"" >> clip-state/posted.csv
echo "POSTED $SLUG zernio=$PID at=$WHEN"

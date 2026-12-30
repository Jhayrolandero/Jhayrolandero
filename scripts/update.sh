#!/bin/zsh
# Draws the snake, the stats and the languages again and uploads them to the branch "pictures".
set -e
export PATH="/opt/homebrew/bin:$PATH"
cd "${0:A:h}/.."
mkdir -p data out
python3.12 scripts/fetch.py
python3.12 scripts/draw.py
for f in out/snake.svg out/streak.svg out/languages.svg; do xmllint --noout $f; done
[[ -d out/branch/.git || -f out/branch/.git ]] || { echo "the folder out/branch is missing"; exit 1 }
cp out/*.svg out/branch/
cd out/branch
git add -- snake.svg streak.svg languages.svg
git diff --cached --quiet && { echo "nothing new"; exit 0 }
git commit -qm "Update the pictures"
git push -q origin pictures
echo "updated"

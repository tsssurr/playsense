#!/bin/bash
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"

if [ -f "$DIR/.venv/Scripts/activate" ]; then
  source "$DIR/.venv/Scripts/activate"
elif [ -f "$DIR/venv/Scripts/activate" ]; then
  source "$DIR/venv/Scripts/activate"
elif [ -f "$DIR/.venv/bin/activate" ]; then
  source "$DIR/.venv/bin/activate"
elif [ -f "$DIR/venv/bin/activate" ]; then
  source "$DIR/venv/bin/activate"
else
  echo "[INFO] Virtual environment tidak ditemukan, membuat .venv baru..."
  python -m venv "$DIR/.venv"
  source "$DIR/.venv/Scripts/activate" 2>/dev/null || source "$DIR/.venv/bin/activate"
  pip install -r "$DIR/requirements.txt"
fi

export FLASK_APP="$DIR/app.py"
export FLASK_ENV=development
echo "=========================================================="
echo "PlaySense: Video Game Rating Classification System"
echo "=========================================================="
python "$DIR/app.py"

#!/bin/bash
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "$DIR/venv/bin/activate"
export FLASK_APP="$DIR/app.py"
export FLASK_ENV=development
echo "=========================================================="
echo "PlaySense: Video Game Rating Classification System"
echo "Buka browser Anda di: http://127.0.0.1:5000"
echo "Tekan CTRL + C untuk menghentikan server"
echo "=========================================================="
python "$DIR/app.py"

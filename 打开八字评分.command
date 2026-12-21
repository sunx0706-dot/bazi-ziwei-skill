#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
if [[ ! -x .venv/bin/python ]]; then
    if command -v uv >/dev/null; then
        uv venv --python 3.12 .venv
    else
        python3 -m venv .venv
    fi
fi
if ! .venv/bin/python -c 'from lunar_python import Solar' 2>/dev/null; then
    if command -v uv >/dev/null; then
        uv pip install --python .venv/bin/python lunar_python==1.5.0
    else
        .venv/bin/python -m pip install lunar_python==1.5.0
    fi
fi
exec .venv/bin/python .claude/skills/bazi-ziwei-report/scripts/score_web.py "$@"

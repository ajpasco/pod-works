# Evals: closed_env (tests/lib/closed.sh) points ZDOTDIR here, so every zsh, a login shell included,
# takes the stand-ins as functions. A login shell puts the system's folders ahead of the stand-ins on
# PATH (macOS path_helper), but not ahead of a function.
gh() { "$CLOSED_BIN/gh" "$@"; }
open() { "$CLOSED_BIN/open" "$@"; }
xdg-open() { "$CLOSED_BIN/xdg-open" "$@"; }
osascript() { "$CLOSED_BIN/osascript" "$@"; }

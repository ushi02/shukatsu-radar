#!/bin/zsh
# Daily unattended shukatsu-radar run. Copy to <workspace>/.radar/ and fill in the two paths.
set -uo pipefail

WORKDIR="/path/to/your/job-hunting-folder"          # the workspace with profile.md
SKILL_DIR=".claude/skills/shukatsu-radar"            # as seen from WORKDIR; absolute is fine too
CLAUDE_BIN="${CLAUDE_BIN:-$(command -v claude || echo "$HOME/.local/bin/claude")}"
PROMPT_FILE="$WORKDIR/.radar/daily_prompt.md"
LOG_FILE="$WORKDIR/.radar/daily_stdout.log"

cd "$WORKDIR" || exit 1

# --allowedTools matches the literal command text: the prompt must call the scripts
# as `python3 -I $SKILL_DIR/scripts/...`, spelled exactly like this.
{
  echo "===== $(date '+%Y-%m-%d %H:%M:%S') run start ====="
  "$CLAUDE_BIN" -p "$(cat "$PROMPT_FILE")" \
    --output-format text \
    --allowedTools "Read Write Edit WebSearch WebFetch Bash(osascript *) Bash(python3 -I $SKILL_DIR/scripts/*)"
  echo "===== $(date '+%Y-%m-%d %H:%M:%S') run end ====="
} >> "$LOG_FILE" 2>&1

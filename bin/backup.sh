#!/bin/sh
# Snapshot of the journal's SQLite database to R2, once a day (or once with `once`).
# `.backup` takes a consistent copy even if the app is writing; copying the file could catch it mid-write.
set -eu

command -v sqlite3 >/dev/null || apk add --no-cache sqlite >/dev/null

snapshot() {
  sqlite3 /data/journal.db ".backup /tmp/journal.db"
  rclone copyto /tmp/journal.db "r2:pantheon-backups/diario/journal-$(date -u +%Y-%m-%d).db" -v
  rclone delete r2:pantheon-backups/diario --min-age 30d -v
}

if [ "${1:-}" = once ]; then
  snapshot
  exit 0
fi

while true; do
  snapshot
  sleep 86400
done

# Backup / Restore
SQLite single-file store. Backup: `cp omniwarden.db backup-$(date +%F).db` while stopped or use `sqlite3 omniwarden.db .backup`. Docker: back up the omniwarden-data volume. Restore: stop, replace file, start, check /health and approvals. Run a restore drill before first paid pilot and monthly after.

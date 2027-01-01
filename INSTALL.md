# Install / Run
Requires Python 3.11+. No third-party dependencies.
Local: see START-HERE.md.
Docker: `docker compose up --build` then http://127.0.0.1:8765/health . Data persists in the omniwarden-data volume. Copy .env.example to .env and set OMNIWARDEN_REQUIRE_AUTH=1 plus bootstrap an admin before exposing beyond loopback; terminate TLS at a reverse proxy.
Backup/restore: stop the service, copy the SQLite file (or volume), restart. Restore by replacing the file. Test restores; an untested backup is a hope, not a backup. See BACKUP-RESTORE.md.

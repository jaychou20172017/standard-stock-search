# Pre-run checks and automatic updates

Run `python3 scripts/ensure_latest.py` in the actual installed skill directory before every invocation. A runtime dependency check or cached result does not replace a fresh network check. The source is the latest official stable GitHub release of jaychou20172017/standard-stock-search, not the main branch or prereleases.

Continue only on exit 0 with ready=true. Older installations download the matching ZIP/checksum, validate SHA256, embedded VERSION, manifest, paths and symlinks, back up managed originals alongside the installation and replace managed files only. Other files are not deleted. VERSION is replaced last; exceptions attempt rollback. A directory lock prevents concurrent installation. The checksum verifies download integrity, not an independent cryptographic signature.

After updated=true, reread the installed SKILL.md and relevant references, recheck dependencies and start the task using the new rules. Dependencies and client configuration are not automatically installed/changed. A filled bundled request template blocks updating until the user saves that business file separately and restores the blank template; it is never silently overwritten.

Network/rate-limit/write/checksum/package/lock failures pause the task. A local version newer than the stable release also pauses rather than downgrading. Review interrupted-update state before clearing a stale lock. Existing installations lacking this updater need one initial manual installation of the official complete package. The mechanism cannot remotely activate an old skill that has no preflight entry.

Helpers may use `python3 scripts/run.py <helper> <arguments>`. Supported helpers are check_runtime.py, read_input.py, workbook_portable.py and workbook.mjs. If this entry installs an update, it pauses the command until the caller reloads the rules and retries. `--check-only` on ensure_latest.py is for maintenance and does not install missing updates. Hosts without local commands must verify the official stable version and reimport the complete package; if that is impossible, stop and describe the limitation.

# ADR-009: Check that the scanner works, not that its processes exist

**Status:** Accepted
**Date:** 18 December 2026
**Decision owner:** Lanre Oluokun

## Context

On 17 December the OpenVAS feed was found to be 26 days old. `plugin_feed_info.inc` read `PLUGIN_SET = "202611210546"` — 21 November. A full `greenbone-feed-sync` was run, pulling Notus, NASL, SCAP, CERT-Bund and gvmd data, and finishing at roughly 20:05. The NVT tree came to 95,109 `.nasl` files at `PLUGIN_SET = "202612170559"`.

The next evening the web interface would not accept a login: **GMP error during authentication**.

Everything that reports health reported health.

| Check | What it said |
|---|---|
| `sudo gvm-start` | `[i] GVM services are already running` |
| `systemctl is-active gvmd` | `active` |
| `systemctl is-active ospd-openvas` | `active` |
| `systemctl is-active redis-server@openvas` | `active` |
| `systemctl is-active gsad` | `active` |

`gvmd.log` told a different story. It was a crash loop, thousands of lines deep:

```
sql_open: PQconnectStart to 'gvmd' failed: connection to server on socket
"/var/run/postgresql/.s.PGSQL.5432" failed: No such file or directory
init_manage_open_db_no_abort: sql_open failed
... BACKTRACE ...
Received Aborted signal
serve_and_schedule: scheduler exited; restarting
```

PostgreSQL was down. gvmd keeps every task, target, credential, report and finding in it. The process existed, so `systemctl` called it active; it could not read or write anything.

Postgres would not restart:

```
FATAL: could not write to file "pg_wal/xlogtemp.2002738": No space left on device
LOG: shutting down due to startup process failure
pg_ctl: could not start server
```

The root filesystem was full: 79 GB total, 75 GB used, **6.1 MB free**.

### What filled it

The feed sync was blamed first and that was wrong. Feed data totals about 2.8 GB:

| Path | Size |
|---|---|
| `/var/lib/gvm` | 1.4 GB |
| `/var/lib/notus` | 769 MB |
| `/var/lib/openvas` | 638 MB |

The real consumers were elsewhere:

| Path | Size |
|---|---|
| `/var/lib/postgresql` | 29 GB |
| `/opt/nessus` | 14 GB |
| `/usr` | 16 GB |

The disk had been close to full for some time. The feed sync was the last 2.8 GB, not the cause.

### How long it was down

The feed sync completed around 20:05 on 17 December. The failure was found at 19:40 on 18 December. The exact moment Postgres died was not captured before the evidence was overwritten, so the outage is bounded at **up to roughly 24 hours**, not measured. That imprecision is itself a consequence of having no monitoring: there is no record of when it stopped working.

### Recovery

Truncating the crash-loop log, clearing the apt cache and vacuuming the journal freed 294 MB — enough for Postgres to start. On recovery it released its own write-ahead log and temporary files, taking free space to 12 GB. gvmd then ingested the SCAP and CERT data it had never seen, finishing at 01:21 UTC with `SecInfo feed sync finished`, including `Assigning EPSS scores to VTs`.

## Decision

**Health checks for this programme must exercise function, not process state.**

Three checks are added to the operating routine, run before any scan session:

| Check | Command | Pass condition |
|---|---|---|
| Disk headroom | `df -h /` | At least 10 GB free. Below 5 GB, stop and reclaim before scanning |
| Database reachable | `sudo -u _gvm psql -d gvmd -c 'select 1'` | Returns a row |
| GMP answering | `sudo runuser -u _gvm -- gvmd --get-users` | Returns the user list |

`gvm-start` and `systemctl is-active` are not accepted as evidence that the stack works. Both reported healthy throughout this incident.

The feed sync is also recorded as a capacity event, not a routine update: it writes several gigabytes and must not be run without confirming headroom first.

## Consequences

**Good**

- A scanner that cannot write results can no longer look identical to one that found nothing. That distinction has now bitten this lab three times in three different forms.
- Disk is treated as a scanning dependency with a threshold, which is what it is.
- The checks are three commands and take under a minute.

**Bad, and accepted**

- The checks are manual and depend on being run. There is no alerting. Building it is not justified for a lab of this size, and the absence is recorded rather than pretended away.
- `/var/lib/postgresql` at 29 GB is larger than a gvmd database with full SCAP and CERT should be, which points to bloat from repeated feed ingests without a vacuum. A `VACUUM FULL` is outstanding. It needs free space to work in, which is why it has not been run yet.
- Nothing in this stack starts at boot. `gvmd`, `ospd-openvas`, `gsad`, `redis-server@openvas` and `postgresql` are all `disabled; preset: disabled`, and `gvm-start` does not manage Postgres at all. A reboot leaves GVM running against a database that is not there, and reports success while doing it. This is left as-is deliberately — the lab is started by hand for each session — but it is now written down.

**Neutral**

- The feed that prompted all of this was genuinely 26 days stale and needed updating. The update was correct; the capacity planning around it was not.

## The pattern this belongs to

Three incidents, one shape:

| Run | What reported success | What was actually happening |
|---|---|---|
| Run 4 (27 Nov) | A credentialed scan completing normally | The login had silently failed; a clean-looking server was an unauthenticated scan |
| Run 6 (12 Dec) | A scan named "non-credentialed" completing in 8 minutes | It had authenticated, and the network port scan never ran |
| This incident (18 Dec) | Four services `active`, `gvm-start` saying "already running" | The database behind all of them had been dead for up to a day |

The rule that comes out of all three: **the thing reporting success is not the thing doing the work.** Check the work.

## Review trigger

Revisit if free space drops below 5 GB, if the `VACUUM FULL` is completed and changes the storage picture, or if the lab moves to a scheduled rather than hand-started model — at which point the manual checks stop being sufficient.

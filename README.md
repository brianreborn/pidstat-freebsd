# pidstat-freebsd

A small FreeBSD-native process statistics utility with a familiar `pidstat`
interface. It reads counters through the base-system `ps` and `procstat` tools;
it does not parse Linux `/proc` or reuse Linux sysstat implementation code.

The initial port supports CPU time, current RSS and memory percentage, page
fault rates, block-I/O counter rates, and voluntary/involuntary context-switch
rates. See `src/pidstat.1` for metric definitions and platform limits.

## Build and install

The candidate FreeBSD port is in `ports/sysutils/pidstat`; it has not yet been
accepted into the official Ports Collection. It fetches the immutable
`v0.1.0` tag from https://github.com/brianreborn/pidstat-freebsd and records the
archive checksum in `distinfo`. With a current ports tree at `/usr/ports`:

```sh
make -C ports/sysutils/pidstat stage stage-qa check-plist package
sudo make -C ports/sysutils/pidstat install
```

The port installs a single architecture-independent Python program and a
manual page. Python 3.11 or newer is a runtime dependency, and the Ports
framework rewrites the script shebang to the selected interpreter. `ps` and
`procstat` are part of FreeBSD base.

The installed paths are `bin/pidstat` and `share/man/man1/pidstat.1.gz`.
The port conflicts with `devel/p5-IPC-Locker`, which also installs `pidstat`.
No procfs mount, daemon, additional Python packages, or root privileges are
required to run it. Local process-inspection policy controls visibility.

## Usage

```sh
pidstat -p 1234 -u -r -d -w 1 5
pidstat -r 2 10
pidstat -I -p ALL 1
```

The first command prints five one-second reports for PID 1234. CPU percentages
use one logical CPU as 100%, and may exceed 100% for multithreaded processes.
`-I` divides CPU percentages by the number of logical CPUs. CPU is the default
report; `-u`, `-r`, `-d`, and `-w` select columns.

Unlike Linux pidstat, the default is all visible processes and a repeating
one-second interval. The first sample is a baseline and is not printed. The
optional count is the number of reports. Use Ctrl-C to stop continuous reporting.

## Development and releases

Use `python3 src/pidstat ...` without installing. Run regression checks with
`python3 -m unittest discover -s tests` on FreeBSD.

Source tags are immutable. Publish each new version's source tag before
generating `distinfo` with `make makesum`. Commit the resulting port metadata
afterward; do not move the tag to include its own archive checksum.

## Metric mapping

| Output | FreeBSD source | Meaning |
|---|---|---|
| `%usr`, `%system` | `procstat -r` user/system time deltas | Percent of one logical CPU |
| `RSS_KiB`, `%MEM` | `ps` | Current resident memory |
| `minflt/s`, `majflt/s` | `procstat -r` page reclaims/faults | FreeBSD rusage fault counters |
| `read_ops/s`, `write_ops/s` | `procstat -r` block reads/writes | File-system I/O operations, not bytes or Linux kB/s |
| `cswch/s`, `nvcswch/s` | `procstat -r` voluntary/involuntary switches | Context-switch rates |

This is intentionally a small monitoring subset, not a claim of complete
Linux sysstat compatibility. Process visibility follows FreeBSD's local
permissions and process-inspection policy.

Processes that disappear, change start time, or lack required counters are
omitted. Start-time comparison uses ps's one-second resolution. Collection
uses sequential snapshots, so very short intervals and large process tables
reduce accuracy. Linux thread, JSON, scheduler, cgroup, and average reports
are not implemented.

# python-hermes-agent (Arch packaging)

Packages Hermes Agent **0.23.1** using Arch's Python and dependencies. This repository is the packaging source, not a fork of the upstream application checkout.

## Build

```sh
makepkg -s
```

Build as a non-root user. Upstream release archives and local patches use fixed SHA-256 checksums. `check()` exercises version/steward identity, system-Python script execution, generated service units, daemon workers, and external plugin publication.

## Runtime integration

- `/usr/bin/hermes` uses the packaged wrapper. Assets are in `/usr/share/hermes-agent`, with TUI assets in `/usr/lib/hermes-agent/ui-tui`.
- The install stamp declares `updateMechanism=external`; update Hermes with the package manager, not `hermes update`.
- Generated systemd units use the wrapper, do not invent `VIRTUAL_ENV`, and retain the configured drain budgets.
- The system Python remains authoritative even if another Hermes install has managed Python tools in the user's data directory.

## Native plugins with distro-owned Python

Upstream's plugin publisher normally resolves a complete Hermes-managed dependency generation. A wheel installed in `site-packages` has no core checkout/`uv.lock`, and must not replace pacman's dependency graph.

The external-install compatibility patch keeps the native manifest/version validation, install lock, config compare-and-swap, code/metadata publication journal and recovery. It publishes plugin selections and staged updates without creating a Python environment or recording a replacement dependency generation.

Plugins with no extra Python packages work normally. Index dependencies must already be satisfied by the current interpreter's distribution metadata. Missing/incompatible dependencies, extras, direct URLs and plugin package builds are refused with an actionable error; install reviewed distro packages rather than using pip against system Python. A plugin that explicitly declares an external Python runtime retains upstream's external-runtime semantics.

The patch is selected only for an `external` install stamp and native plugin selection/staged-update operations. Source installs keep upstream's managed-environment behavior. It does not change Cron, message delivery or model execution, and it does not auto-enable any plugin or restart the Gateway.

Do not work around publication errors with dummy lockfiles or direct edits to `plugins.enabled`. Test a real `hermes plugins install ... --enable`, then read back plugin state; installer exit status alone is insufficient.

## Validation for 0.23.1-1

- Clean `makepkg` build completed as the non-root `mai` user, including the dashboard and TUI.
- Package integration checks and eight external-publication regression tests passed. The regression tests were observed failing before the compatibility implementation; receipt coverage was added and fixed separately.
- 39 upstream worker-publication/journal tests passed with the install-root environment unset (they exercise source-managed fake projects, not the external branch). An initial run inherited the external package stamp and incorrectly selected external behavior; it failed and was not counted as a pass. The entire upstream suite was not run.
- The staged **package artifact**, not just the source checkout, completed native Lively install/enable, state read-back, disable, re-enable and forced pinned replacement in a disposable home. No managed dependency environment was created. This is not real Gateway/message-delivery acceptance.
- Archive contents include the external-publication module, wrapper, stamp, dashboard, TUI and both TUI Python helper scripts. `makepkg` reports a source-directory reference in the upstream dashboard freshness metadata (`hermes-build.json`); no executable or loader path depends on that build directory.

Package installation and Gateway restarts are separate operations. Local administrators may have post-upgrade hooks that restart the Gateway; inspect those before installing into a live host.

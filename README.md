# Homebrew tap: pi-shared and model-gateway

[![Homebrew package](https://github.com/GeorgeTheo99/homebrew-tap/actions/workflows/test.yml/badge.svg)](https://github.com/GeorgeTheo99/homebrew-tap/actions/workflows/test.yml)

Install a Pi coding-agent environment with explicit, modular setup. The public
package/command is **pi-shared**; start with the
[main project README](https://github.com/GeorgeTheo99/pi-shared).
Installation orchestration lives in
[pi-setup](https://github.com/GeorgeTheo99/pi-setup). Shared resources and services
remain independent repositories, not vendored copies in Homebrew.

## Install

Review [the formula](Formula/pi-shared.rb) and its source before granting trust.
The first command persistently trusts only this formula, including future
revisions—not the entire tap. On older Homebrew versions without `brew trust`,
omit that first command.

```sh
brew trust --formula georgetheo99/tap/pi-shared
brew install georgetheo99/tap/pi-shared
pi-shared setup
pi
```

### Homebrew trust errors

If Homebrew refuses to load `georgetheo99/tap/pi-shared` from an **untrusted
tap**, review [the formula](Formula/pi-shared.rb) and its source before granting
trust. If you trust this package, run:

```sh
brew trust --formula georgetheo99/tap/pi-shared
brew install georgetheo99/tap/pi-shared
pi-shared setup
```

The explicit `--formula` command works even before the tap is installed, so run
it first if `brew tap` failed. It persistently trusts this formula, including
future revisions, without trusting every formula, cask, and command in the tap.
No separate `brew tap` or global trust bypass is needed.

On Homebrew 6.0.22, repeated trust rejections during tap validation can end with
`Cannot tap georgetheo99/tap: invalid syntax in tap!`. When preceded by those
trust errors, that final message does not establish a Ruby syntax defect. If
installation still fails after granting trust, inspect the new error rather
than broadening trust.

### Optional npm mirror

On networks that require an approved npm mirror, set the generic
`HOMEBREW_NPM_REGISTRY` override before installing or upgrading. Use a
credential-free HTTPS registry URL (no userinfo, query, or fragment):

```sh
HOMEBREW_NPM_REGISTRY=https://npm-mirror.example.com/ brew install georgetheo99/tap/pi-shared
```

Homebrew 7 filters ordinary `npm_config_registry` variables. This explicit
Homebrew-prefixed setting is forwarded to npm without reading user npmrc files;
the committed lockfile and integrity verification remain unchanged. Persist it
in your own Homebrew environment configuration when required for future upgrades.
Without the setting, npm's public registry remains the default. No organization
or private overlay is assumed by this formula.

### Preview setup

Preview without changing anything:

```sh
pi-shared setup --help
pi-shared setup --mode cloud --plan
pi-shared status
```

The formula pins pi-setup **v0.1.57** and its source SHA-256, with a locked Pi
**1.5.0** runtime whose packages are all at least seven days old.
Pi 0.99+ adds built-in MCP, codemode and `tool_search`; Pi 1.0 renames the Azure
provider to `azure` and normalizes MCP namespaces (`-` becomes `_`). An installed
`pi-mcp-adapter` replaces the built-in MCP support until it is removed.
Check the package CI above before relying on a new release.
Development installs can use `brew install --HEAD GeorgeTheo99/tap/pi-shared`.

## Optional Claude Code bridge

`pi claude` is the optional Homebrew Claude Code launcher. It uses the bundled
Pi and Homebrew Node regardless of your shell's Node version. Run
`pi claude --help` for setup or `pi claude --version` for the bundled Pi
version. The `pi-claude` executable remains available for scripts. Unlike `pi-anthropic`, it uses the Claude Code bridge,
not Pi's native Anthropic provider. It keeps bridge settings and sessions in
`~/.pi-claude/agent`,
separate from the default Pi profile. It clears inherited `ANTHROPIC_API_KEY`,
`ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` so those exports do not override
Claude Code's configuration. Installing `pi-shared` does not install the bridge
or sign you in.

With Claude Code installed, sign in and opt in to the bridge extension.
The pinned bridge below was tested with the bundled Pi 1.5.0; check compatibility
before changing bridge versions.

```sh
claude auth login
pi claude install npm:pi-claude-bridge@0.11.0
pi claude --list-models
pi claude
```

`pi fable`, `pi opus`, `pi sonnet` and `pi haiku` open the newest bridge model of
that family (for example `claude-opus-5-5`), so a new Claude release is used as
soon as the bridge lists it. Models the bridge hides are never picked, and
without a bridge profile they fail like `pi claude` instead of sending a prompt.
A configured model alias with the same name keeps its route; use `pi -- opus`
to send the word as a prompt.

Already using a local `pi-claude` shell function? Upgrade and check the packaged
command by absolute path so the old function can't shadow it:

```sh
brew update
brew upgrade pi-shared
"$(brew --prefix pi-shared)/bin/pi-claude" --list-models claude-bridge
```

Once you see a `claude-bridge` provider row, remove the old function from your
shell startup file and open a new shell. The launcher reuses
`~/.pi-claude/agent`; no profile migration or separate Pi installation is needed.

Keep upgrading the runtime through Homebrew. Homebrew upgrades leave the bridge
profile and extension alone; use `pi claude list` to see installed extensions
and `pi claude install` to select a compatible bridge version.

### Troubleshoot shortcuts

Launcher failures are reported in the terminal, not as desktop notifications.

- **Claude bridge:** `pi claude --list-models` checks whether the bridge
  registers models without sending a prompt. It does not verify Claude Code
  login; use `claude auth status` for that. If a configured model alias is
  already named `claude`, use `pi-claude` for the bridge or rename that alias.
- **ChatGPT:** `pi models --direct` lists configured shortcuts, not login
  status. Use `/login` in Pi and choose **Sign in with ChatGPT** if auth fails.
- **Runtime:** If `pi --version` fails before any model loads, check Homebrew.
  A `dyld` error naming Node and a missing dylib points to the Node formula
  in the error, not your provider login.
- **Literal prompts:** Use `pi -- openai`, `pi -- claude` or `pi -- opus` to send the word
  as a prompt rather than invoking a shortcut.

## model-gateway

[model-gateway](https://github.com/GeorgeTheo99/model-gateway) is a self-hosted
model router: one local OpenAI/Anthropic-compatible endpoint in front of cloud
providers and local models. Review [the formula](Formula/model-gateway.rb), then:

```sh
brew trust --formula georgetheo99/tap/model-gateway
brew install georgetheo99/tap/model-gateway
model-gateway install   # config + empty catalog, LaunchAgent on 127.0.0.1:9111
model-gateway admin     # copies the generated admin key and opens the admin UI
```

Add a connection in the admin UI, discover its models and register them.
Config, catalog, provider keys and the usage ledger live in
`~/Library/Application Support/model-gateway` and survive upgrades; the locked
Python environment is built in `$(brew --prefix)/var/model-gateway/venv`.

- Upgrade: `brew upgrade model-gateway && model-gateway restart`
- Remove: `model-gateway uninstall` (stops the LaunchAgent), then
  `brew uninstall model-gateway` and `rm -rf "$(brew --prefix)/var/model-gateway"`.
  State in Application Support is retained.

`pi-shared setup --with model-gateway` installs the gateway from a git checkout
instead; use one or the other on a machine, since both register the same
`com.local.model-gateway` LaunchAgent.

## What gets installed

- macOS prerequisites: Homebrew Node (Pi requires >=22.19.0), `python@3.12`,
  `uv`, and Git. The core package does not require Apple Silicon.
- The Pi CLI and setup orchestrator under Homebrew `libexec`. npm uses the
  committed lockfile with lifecycle scripts disabled; its cache/config stay in
  the disposable build directory. `pi` is a thin dispatcher; `pi-upstream` is
  the stock-runtime symlink used for recovery and SDK discovery. `pi claude`
  is the opt-in [Claude Code bridge launcher](#optional-claude-code-bridge).
- **Nothing is provisioned automatically:** no Pi profile or shell changes,
  credential prompts, service registration, or LLM downloads during
  `brew install`. Homebrew still manages its normal prefix/cache/dependencies.

Only explicit `pi-shared setup` clones selected modules, installs their locked
dependencies, wires profiles and CLI configuration, starts their services, and runs
module checks. Package **0.1.17+** is CLI-first: flags, saved choices and defaults
resolve a plan, followed by one approval. Package **0.1.18+** adds a focused
remote flow: endpoint → credential-file path → confirmation, with private HTTP
consent when needed. Other missing inputs fail with flag guidance. `pi-shared setup --guided` opts into arrow-key menus, Space/Enter
checklists, and a scrollable plan defaulting to Cancel. No typed option names or
repeat-until-keep loop. `--guided --plan` stays read-only and opens no menus;
`--guided --yes` is rejected. EOF/Ctrl-C cancels; completed work is not rolled
back. Cloud credentials remain yours to configure.

| Setup mode | Modules |
|---|---|
| Direct | Shared resources and browser-worker; native subscriptions/API keys, no gateway/oMLX |
| Cloud | Shared resources, model-gateway, browser-worker |
| Local | Same modules, plus explicit oMLX choices |
| Both | Cloud and local choices |
| Later | Shared resources and browser-worker; configure models later |
| Existing gateway | Shared resources and browser-worker; direct remote server access, no local gateway/oMLX |

For native Pi subscriptions/API keys without model-gateway, choose **Direct** or
run `pi-shared setup --mode direct`. Authentication and model selection remain in
Pi (`/login`, `/model`); `pi openai` is the Codex subscription shortcut and
uses the saved Codex model default, not API-key billing. Missing Codex context
overrides are set to the reviewed 872K ceiling on setup/update; existing overrides
and direct OpenAI API models remain unchanged. To change the saved Codex context
for future sessions, run `pi openai --set-context=standard|max` (272K or 872K
for all six reviewed models); subsequent updates preserve this choice. Existing gateway selections are not migrated automatically.
See [direct providers](https://github.com/GeorgeTheo99/pi-shared/blob/main/docs/direct-providers.md).

For an existing server gateway, supply the endpoint directly or start its focused
prompt flow; native providers remain available and unrelated menus are skipped:

```sh
pi-shared setup --gateway-url https://server.example-tailnet.ts.net/model-gateway
pi-shared setup --with existing-gateway # endpoint → credential-file → confirmation
```

Safe reverse-proxy prefixes are preserved. Use `--gateway-key-file` to supply
the private credential-file path explicitly; `--yes`, `--plan`, and non-TTY
runs never prompt for missing values.

Use an already-provisioned client key in an owned, non-symlinked `0600` file.
Trusted private/Tailscale HTTP requires a numeric private IP and explicit
`--allow-private-http`. Setup reads the authenticated catalog but does not modify
or manage the server; updates/status check the saved connection offline. See
[remote gateway setup](https://github.com/GeorgeTheo99/pi-shared/blob/main/docs/existing-gateway.md).

Omnigent compatibility is opt-in, not a dependency of normal setup:

```sh
pi-shared setup --mode cloud --with-omnigent --plan
pi-shared setup --mode cloud --with-omnigent
pi-shared status --require-omnigent
```

This adds native-Pi prerequisite/package checks only. It does not install
Omnigent, launch sessions, or verify inference; see the
[compatibility contract](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/omnigent-compatibility.md).

Fresh defaults include browser-worker/Chromium and skip search; reruns keep saved
selections. browser-worker's repository is private: without access to it, setup
skips it with a warning and retries on later runs; `--without-browser` stops trying.
`--guided` asks about browser installation; flags `--with-browser` /
`--without-browser` select explicitly. Search choices are:

- **Local:** install the Brave search broker, collecting a private key file or
  hidden key input before approval; no pre-clone required.
- **Existing:** configure a compatible MCP endpoint and optional private bearer
  token. It must expose `web_search(query, num_results)` and
  `web_fetch(url, max_chars)` through direct JSON MCP. Version 0.1.20 checks
  inventory and basic argument schemas during approved setup, before saving
  search config; redirects, SSE and session-required inventories fail clearly.
  Actual tool calls/provider readiness are not tested. Authentication requires
  HTTPS or loopback HTTP.
- **Skip:** leave existing search routing and services alone.

Use `--search local --brave-key-file /absolute/private.key` or
`--search existing --search-url https://search.example/mcp` for explicit choices.
Add `--search-key-file /absolute/broker.key` when needed. Preview with `--plan`,
which never reads credential files or connects to servers. Keys stay out of
plans/receipts; writes occur only after approval. Provider searches are not tested.
`--with-search` remains compatible with older pre-provisioned installations.
Optional private-app browser binaries and PowerPoint tools remain separate.

Native Mac computer use is a separate opt-in in **0.1.21+**:
`pi-shared peekaboo plan --json` previews the configuration; Pi's `/setup peekaboo`
provides the guided front end when the updated shared module is loaded. Installation
or configuration requires approval of an exact plan. Package **0.1.23+** adds
schema-v2 selection of direct CLI or desktop-app Bridge permission ownership.
Direct mode exposes the full catalog; the 4.5.0 Bridge compatibility mode disables
only Peekaboo's broken `browser` tool and retains the other 25 tools. Pi's existing
browser tools are unchanged. Both routes use the existing MCP adapter, not a new
native computer-use wrapper. Recognized existing routes are preserved; conflicting
entries are never silently migrated. Install/start the app and unlock the desktop
manually before testing native actions.
The optional Apple Silicon compatibility installer is pinned to signed Peekaboo
4.5.0 with explicit older-version warnings; no automatic downgrade or OS permission
grant is performed. CLI/permission checks are not MCP or desktop verification.
See the [Peekaboo setup contract](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/peekaboo.md).

Package **0.1.22+** and updated shared modules expand `/setup` to ten entries:
search/research, browsers, MCP, project development tools, document prerequisites,
Apple prerequisites, a private knowledge base, models, diagnostics and Peekaboo.
Plans show evidence and scope first. Exact-plan approval can create missing
project configs or a new private KB metadata layout; existing files and trust are
preserved. Broader installers and indexing remain explicit terminal handoffs.
Private books are not bundled or uploaded. See the
[capability contract](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/capabilities.md).

After setup, use `pi models`, `pi openai`, or `pi <model-alias>`.
Package **0.1.9+** and the updated shared module display grouped model aliases;
`pi models --local|--cloud|--direct` filters groups, `--verbose` shows routes,
and `--json` emits structured data. `pi --launcher-list` retains legacy TSV.
Older shared modules keep list/help translation; new options require
`pi-shared update`. Unconfigured `pi models` never starts a model session.
`pi openai --default` saves the default and exits; bare `pi` starts with your
saved choice. `pi --launcher-refresh` refreshes local routing metadata. No
placeholder model catalog or generated shell functions are needed. Setup/update
migrates recognized legacy launcher wiring with a private backup, preserving
unrelated shell content. Existing shells need one restart to drop old functions.
Normal Pi commands remain available, including `pi list` for packages; use
`pi -- openai` to send the literal prompt rather than select the alias.

If another installation already owns `pi`, reconcile the link conflict
deliberately—never use `brew link --overwrite` blindly.

## Local models and recovery

```sh
pi-shared setup --local --guided
```

Choose existing local oMLX discovery, a **new** Homebrew oMLX installation
(Apple Silicon/macOS 15+), or instructions for later. Without `--guided`, use `--omlx existing|install|guide`;
the default is saved selection or guidance. Setup does not replace an
existing oMLX service manager. Review model download size and memory needs in
oMLX before downloading; **no LLM weights are downloaded by pi-shared**.
Discovery is not inference: local Pi/gateway routing and an actual model smoke
remain explicit. The gateway's HTTPS cloud onboarding generator is not suitable
for local HTTP oMLX URLs.

`pi-fallback` is an independent optional **recovery prototype**. Setup can show
preparation guidance, but this tap does not yet provide a recovery formula or
claim offline readiness. Its independent runtime, compatible weights, and real
model/tool test are required before it can be relied on.

See [full setup documentation](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/homebrew.md)
for exact flags, service ownership, credentials, readiness boundaries and tests.

## Update or uninstall

**Routine updates: `pi-shared update`, or bare `pi update` with package 0.1.11+.**
Both use the owning package's updater for the runtime and saved modules.
Explicit `pi update` arguments retain stock behavior: for example,
`pi update --extensions` updates Pi packages only. Use `pi-shared update --plan`
for a managed preview. The saved component selection is reused,
so there is no repeated questionnaire. The command upgrades its owning Homebrew
package, re-executes the updated CLI, applies changed selected components,
synchronizes shared dependencies, refreshes shortcuts and verifies everything.
Unchanged services are not restarted; prerequisite changes or repair retries may
reapply selected services. `pi-shared update --plan` is read-only.
The runtime follows the published formula pin, not npm's latest release. There
is one supported runtime, with no alternate channel or automatic fallback.
Runtime bumps must pass a fresh-cache full-lockset installation through the
maintainer's required approved registry and runtime compatibility checks before
publication; setup CLI releases can keep the same runtime pin. See the
[runtime promotion policy](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/homebrew.md#runtime-promotion-policy).
Restart running Pi sessions after any runtime change; `/reload` is not sufficient.

Alias launches refresh changed local routing data without software upgrades,
service restarts or model/provider calls. Manual model edits are protected rather
than overwritten; no shell prompt hook is installed. Older receipts require one setup
run with original custom overrides to capture missing update settings. See
[the update contract](https://github.com/GeorgeTheo99/pi-setup/blob/main/docs/updates.md).

The lower-level operations remain available:

- `pi-anthropic` opens the native Anthropic shortcut only when direct launchers
  are enabled. Sign in inside Pi with `/login anthropic` for Claude OAuth (extra
  usage billed per token), or use an Anthropic API key. It never logs in during
  setup and does not turn an unavailable shortcut into an inference prompt.
- `brew upgrade GeorgeTheo99/tap/pi-shared` updates the packaged orchestrator
  and pinned Pi runtime. Bare `pi update` delegates to the managed updater in
  package 0.1.11+; explicit stock self-update flags and global npm do not manage
  this runtime. For HEAD installs: `brew upgrade --fetch-HEAD GeorgeTheo99/tap/pi-shared`.
- `pi-shared setup --mode ... --update` explicitly updates/reinstalls selected
  writable modules. Include optional selections again. Homebrew upgrades do not
  run these installers or restart their services.
- `brew uninstall GeorgeTheo99/tap/pi-shared` removes the packaged CLI/runtime,
  **not** your modules, profiles, sessions, credentials, models or services.
  Manage/stop services with their own documented operators before removing
  prerequisites; do not delete HOME directories wholesale. `brew untap
  GeorgeTheo99/tap` removes tap metadata only.
- There is no `brew services start pi-shared`: gateway/browser/search keep
  their own service managers. Opt-in oMLX uses its upstream Homebrew service.

## Maintainers

Publish an approved immutable pi-setup archive, inspect its contents, and pin it:

```sh
python3 scripts/pin-release.py "$VERSION" "$HTTPS_TARBALL_URL" --sha256 "$EXPECTED_SHA256"
ruby -c Formula/pi-shared.rb
python3 -B -m unittest discover -s tests -v
```

The helper requires Python >=3.11 and macOS curl. It rejects URL credentials,
queries, and fragments; permits HTTPS redirects only; caps downloads at 25 MiB,
90 seconds and 5 MiB/s; checks gzip magic; optionally verifies an independently
obtained checksum; and atomically edits only the stable formula stanza. It never
extracts, executes, installs or publishes. A checksum is not provenance or
compatibility proof: inspect the actual source and test it independently.

The macOS workflow installs this exact committed tap checkout, chooses stable
or HEAD according to its formula, and runs `brew test`. It verifies the installed
`pi-shared -h` capability overview and all 12 preview-first recipes in
`pi-shared setup -h`, each with an empty HOME before any service setup. A real 24×80 terminal
smoke checks CLI-only confirmation, keyboard-guided navigation, read-only plans,
and cancellation without provisioning. It exercises native
direct-only setup with a custom saved profile, unchanged native auth and only
missing Codex max-context overrides added to native models,
then verifies rerun/update/status without gateway services. It also exercises direct
remote setup against an authenticated fake loopback gateway in disposable HOME,
then stops that server and verifies offline update/status. No real provider is
contacted. It also explicitly runs Cloud-mode setup and status in another
disposable HOME on the ephemeral CI runner,
checking the recommended gateway/browser services without provider/model calls.
It also verifies the saved update flow, unchanged-service PIDs, and the owning
Homebrew re-exec path.
It does not touch your machine's services or select oMLX/search/recovery.
Offline helper tests and Ruby syntax checks do not replace that installation
and setup gate. pi-setup's isolated minimal smoke separately tests real extension
dependencies and SDK profile loading. Module refs still include
`main`; full-stack immutable dependency pinning and bottles are not claimed.

License: Apache-2.0.

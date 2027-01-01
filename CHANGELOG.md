# Changelog

Every `vX.Y.Z` tag gets a section here and a GitHub release whose body is that
section. `releases.atom` on the GitHub remote is then a zero-maintenance feed
for operators, and Renovate attaches the entry to consumers' bump PRs. See
"Cutting a release" in [contributing.md](contributing.md).

The version recorded here is `application_version` in
`src/cadastre/release-compatibility.json`, which is attested to every released
image as the schema-compatibility predicate.

## Unreleased

## [0.3.0] - 2027-01-01

### Added

- Added product and system views built from catalog relationships. [PR #85](https://github.com/TheDancingDeveloper-org/cadastre/pull/85) · [`76e3922b`](https://github.com/TheDancingDeveloper-org/cadastre/commit/76e3922b07743cae9998ebcf31474636448fb9ff)
- Added read-only k3s node inventory with roles, aliases, capacity, pressure conditions, and support for projected service account tokens. [PR #78](https://github.com/TheDancingDeveloper-org/cadastre/pull/78) · [`953644d3`](https://github.com/TheDancingDeveloper-org/cadastre/commit/953644d3139d5e34fa5e85b40d0114ae9d0cb6ad) · [PR #86](https://github.com/TheDancingDeveloper-org/cadastre/pull/86) · [`459dc8bb`](https://github.com/TheDancingDeveloper-org/cadastre/commit/459dc8bb1786a0f10bd573b0f47853ff434dbae0)
- Added Tailscale device aliases, connectivity and SSH evidence, and scoped OAuth support. [PR #86](https://github.com/TheDancingDeveloper-org/cadastre/pull/86) · [`459dc8bb`](https://github.com/TheDancingDeveloper-org/cadastre/commit/459dc8bb1786a0f10bd573b0f47853ff434dbae0)
- Added host access guidance, alias-based lookup, and a Kubernetes NetworkPolicy reachability check. [PR #73](https://github.com/TheDancingDeveloper-org/cadastre/pull/73) · [`b3f10e9e`](https://github.com/TheDancingDeveloper-org/cadastre/commit/b3f10e9eae71ddb66dc6552f5fc80ee89bf96f7a) · [`17930b58`](https://github.com/TheDancingDeveloper-org/cadastre/commit/17930b583c6f0af78a07c13f3d23f79fe6cdffbd) · [PR #74](https://github.com/TheDancingDeveloper-org/cadastre/pull/74) · [`49352b73`](https://github.com/TheDancingDeveloper-org/cadastre/commit/49352b73328ed9c2920ece816894e4da9dccc831) · [`aa968758`](https://github.com/TheDancingDeveloper-org/cadastre/commit/aa968758d2bc04a05571885b0c095a0e8b413179) · [PR #76](https://github.com/TheDancingDeveloper-org/cadastre/pull/76) · [`04d7ed61`](https://github.com/TheDancingDeveloper-org/cadastre/commit/04d7ed617f78f5228a889b68db7b193c06e10f93) · [PR #77](https://github.com/TheDancingDeveloper-org/cadastre/pull/77) · [`b39abab5`](https://github.com/TheDancingDeveloper-org/cadastre/commit/b39abab5405c2f5550e75bf71e49302717c8fc9b)
- Added metrics and an alert for sources that stay stale beyond their configured freshness window. [PR #75](https://github.com/TheDancingDeveloper-org/cadastre/pull/75) · [`6ba84ab4`](https://github.com/TheDancingDeveloper-org/cadastre/commit/6ba84ab45f5b80d8bc65fa16ce69fbfaffd50beb) · [`18cef4a6`](https://github.com/TheDancingDeveloper-org/cadastre/commit/18cef4a6dab2327d4fb7b31ab681d3c82ca4da5e)

### Fixed

- Restored MCP client recovery after upstream session expiration or restart by returning HTTP 404 for expired or unknown session IDs. [PR #84](https://github.com/TheDancingDeveloper-org/cadastre/pull/84) · [`42841555`](https://github.com/TheDancingDeveloper-org/cadastre/commit/42841555e408be93387b00ee2e966809cf2c221e)
- Classified upstream quota errors as rate limits and retained previous collector evidence when throttled. [PR #86](https://github.com/TheDancingDeveloper-org/cadastre/pull/86) · [`459dc8bb`](https://github.com/TheDancingDeveloper-org/cadastre/commit/459dc8bb1786a0f10bd573b0f47853ff434dbae0)

### Changed

- Retired Komodo collection. [PR #82](https://github.com/TheDancingDeveloper-org/cadastre/pull/82) · [`9e2b7590`](https://github.com/TheDancingDeveloper-org/cadastre/commit/9e2b7590f4c9e7c28d5a4bc34f85ea33d8e441eb) · [`6b99ee42`](https://github.com/TheDancingDeveloper-org/cadastre/commit/6b99ee422ebc28045c0247484f7f5b069abf942b)
- Updated the server and GUI build dependencies, including Python 3.15 with matching CI coverage. [PR #43](https://github.com/TheDancingDeveloper-org/cadastre/pull/43) · [`deb32307`](https://github.com/TheDancingDeveloper-org/cadastre/commit/deb32307f9b360802df7d3e7e0d49d66685a0007) · [PR #44](https://github.com/TheDancingDeveloper-org/cadastre/pull/44) · [`1c5cf984`](https://github.com/TheDancingDeveloper-org/cadastre/commit/1c5cf984fd6e653f81760a6e592c944d43878941) · [PR #45](https://github.com/TheDancingDeveloper-org/cadastre/pull/45) · [`e3393e94`](https://github.com/TheDancingDeveloper-org/cadastre/commit/e3393e948a2d33de1b51401070cceb0b3b50714d) · [PR #63](https://github.com/TheDancingDeveloper-org/cadastre/pull/63) · [`b4be1b24`](https://github.com/TheDancingDeveloper-org/cadastre/commit/b4be1b24314b62a04a457883f051b8527daffcf0) · [PR #65](https://github.com/TheDancingDeveloper-org/cadastre/pull/65) · [`c29df0c3`](https://github.com/TheDancingDeveloper-org/cadastre/commit/c29df0c3e09591283178c58d24e458b545d93881) · [PR #87](https://github.com/TheDancingDeveloper-org/cadastre/pull/87) · [`e4cfb363`](https://github.com/TheDancingDeveloper-org/cadastre/commit/e4cfb363bf41250520c05f8d8ca7e33e10d858ba) · [PR #88](https://github.com/TheDancingDeveloper-org/cadastre/pull/88) · [`6f4ef486`](https://github.com/TheDancingDeveloper-org/cadastre/commit/6f4ef48685b744a3b0f1395e340b0a6a83234ecb)

## v0.2.7

### Added

- `hypervisor-proxmox` now fully indexes each Proxmox host: guest status, PVE tags,
  live CPU/RAM/disk usage and guest IP addresses, plus per-node storage pools and
  disk SMART health. Guests are placed under their PVE node, and a new `id_map`
  setting maps guest names to catalog ids (WI-2146, #60).

## v0.2.6

### Added

- **Host role `external`.** A third-party service endpoint we depend on
  (LLM/API vendor) without inventing a pseudo-host. Never a placement target:
  `context_for` lists it under exclusions with "third-party provider; not a
  placement target". Because no collector can reflect it, `add`/`update`/`delete` are
  allowed for an external host, services running on it, and their endpoints;
  every other source-authoritative refusal is unchanged. (WI-1257)
- **`lookup tag:<tag>`.** Lists every declared entity carrying a tag, with
  provenance and quoted notes; `--kind` narrows it, an unused tag answers
  empty. `brief` service rows now carry `tags`. (WI-1258)

### Fixed

- HTTP `/lookup/<id>` decodes the percent-encoded id the remote client sends,
  so ids containing `:` (`tag:llm`, `infisical:apps-...`) resolve through the
  bridge.

## v0.2.5

### Added

- **`lookup(query=...)` — find by words.** Every one of 27 logged `lookup`
  failures was a caller passing a phrase where an exact `entity_id` was
  required. `lookup` now takes `entity_id` *or* `query`; a query ranks
  declared and observed entities and secrets by token overlap (CLI `cadastre
  search`, HTTP `GET /search`). Secret hits carry store, project id and slug,
  environment, path, server, and a ready agent-auth manifest line
  (`VAR PROJECT_ID SECRET_NAME`). (WI-848)
- **`credential_for(service, action)`.** Ranked secrets for acting on a
  service, from name matches and declared `consumes_secret`, with action hints
  (`deploy`, `ssh`, `push`, ...) and retired/revoked names ranked last. CLI
  `cadastre credential-for`, HTTP `GET /credential-for`. (WI-848)
- **`dns_chain(hostname)`.** Record -> ingress edge -> node -> service from
  collected evidence, flagging e.g. a proxied hostname that points at a
  workload node instead of the ingress edge fronting it (the 2026-08-26
  outage). Catalog-only; never resolves live. CLI `cadastre dns-chain`, HTTP
  `GET /dns-chain`. (WI-848)
- **`secret_describe(ref)`.** A secret's project slug and id, environment,
  path, server, version, timestamps, consumers, and value *shape* (length,
  newline/CR counts, JSON parse) — never the value. The `secrets-infisical`
  collector now computes the shape in its own process and emits it in an
  `x-secret-store` block; `orchestrator-gitops` records interpolated variable
  names (`x-orchestrator.variable_refs`) so consumers can be named. CLI
  `cadastre secret-describe`, HTTP `GET /secret-describe`. (WI-864)

### Changed

- **MCP tool schemas say what each argument is for.** Every argument carries
  a description, and a malformed call is answered with the required and
  accepted arguments, a "did you mean" for common misnamings, and an example
  call. Streamable HTTP now enforces `context_for`'s `intent` as required —
  previously a missing `intent` reached the use case as an empty string.

## v0.2.4

### Added

- **Hyper-V hypervisor collector.** Cadastre had a Proxmox collector but none
  for Hyper-V, so a Hyper-V guest was unobserved where an equivalent Proxmox
  guest resolved in `lookup`. The new `hypervisor-hyperv` collector reads a
  read-only JSON inventory of the host's guests (the `Get-VM` shape, exposed
  over HTTP by a small read-only shim) and emits the same neutral `host`
  observations Proxmox does — each guest as a `server` with `hosted_in`, the
  host itself as a `hypervisor` — reflecting only what the model already
  carries. A guestless host is a credible empty, so it keeps the default
  `empty_expected` rather than Proxmox's override. ([#35])

- **Tailnet liveness on the Tailscale collector.** `vpn-tailscale` already
  emitted hosts, but nothing distinguished a live tailnet node from a dormant
  one, so an offline node read as a current host. It now attaches `online`,
  `last_seen`, `addresses`, and `os` as `x-tailscale` evidence — the same
  attribute mechanism `orchestrator-gitops` uses — because the neutral `host`
  has no home for any of it and inventing a state field would put the two host
  collectors at odds. ([#34])

### Fixed

- **`lookup` no longer reads a stale collector as confirmation.** The v0.2.3
  `confirmation` status read `confirmed` whenever any collector had reported an
  id — including one whose most recent run failed (`unreachable`) or is past
  its TTL, whose prior entities `collect` deliberately retains. The record then
  read as probe-backed while its only evidence had since gone dark — the same
  "looks current while unverified" failure the confirmation work set out to
  close. A match from a stale source now yields a `stale` status ("no fresh
  collection has confirmed it since `<as_of>`") rather than `confirmed`, and a
  fresh collector still confirms despite a stale one beside it. ([#28])

### Changed

- **MCP SDK and base-image bumps.** The MCP SDK moves from 2.0.0 to 2.1.1,
  which drops `FastMCP` from `mcp.server.fastmcp`; the adapter already falls
  back to `mcp.server.mcpserver.MCPServer`, so both transports are unchanged for
  callers. The `node`, `nginx`, and `python` base images and the GUI toolchain
  are bumped alongside it. These change the bytes of the released images and
  wheel without changing behaviour.

[#34]: https://github.com/TheDancingDeveloper-org/cadastre/issues/34
[#35]: https://github.com/TheDancingDeveloper-org/cadastre/issues/35

## v0.2.3

### Added

- **`lookup` distinguishes a declaration from a collector's confirmation.** A
  declared entity with no collector behind it read as current truth while being
  unverifiable — the way an offline host or an un-enumerated hypervisor guest
  keeps mirroring its declaration with nothing to signal that no collector ever
  looked. A declared lookup now carries a `confirmation` status: `confirmed` (a
  collector reported this id), `unconfirmed` (collectors of this kind ran but
  none reported it), or `unobserved` (no collector reports this kind at all, so
  the state shown is the declaration only). ([#28])

### Fixed

- **`check` validates Compose overlays that use `!reset` / `!override`.** The
  shared YAML loader had no constructor for the Compose-spec merge tags, so an
  overlay stopped at the loader with "could not determine a constructor for the
  tag" while its base composed clean. The loader now sees through both tags —
  `!reset` to null, `!override` to the value beneath it — so overlays are
  checkable like any base file. The tags appear only in Compose, never in a
  declared catalog file. ([#22])
- **`lookup` finds observed-only entities by natural name or reference.**
  Observed-only secrets are keyed `infisical:<store>-<lowercased-key>` while a
  human types the bare name; exact-id matching missed them and then asserted
  "no collector has observed one" — the confidently-wrong answer that had a
  session ask for a credential already in the store. On an exact miss, `lookup`
  now falls back to a normalised name/reference match and returns the
  candidates. ([#23])
- **`brief` counts observed-only secrets instead of hiding them.** The secrets
  section listed only the declared `secret_refs` and presented them as the
  whole set; the observed-only secrets a collector had seen were invisible, so
  an agent reading the brief as the estate map concluded "no such credential"
  for secrets already in the store. It now shows a declared / observed-only
  split with per-store counts (names stay out, so context cost stays bounded).
  ([#24])
- **`drift` filters reach the CLI and the remote MCP bridge.** The query layer
  and stdio tool already supported `category` / `kind` / `source` / `limit` /
  `summary_only`, but the remote MCP bridge forwarded an empty argument map and
  the CLI wired only `--exit-code` — so over MCP `drift` stayed one monolithic
  dump that overruns the tool-result cap, and from the shell the filters were
  unreachable. The bridge now forwards the arguments and the CLI grows the
  matching flags, including `--summary-only`. ([#25])

[#22]: https://github.com/TheDancingDeveloper-org/cadastre/issues/22
[#23]: https://github.com/TheDancingDeveloper-org/cadastre/issues/23
[#24]: https://github.com/TheDancingDeveloper-org/cadastre/issues/24
[#25]: https://github.com/TheDancingDeveloper-org/cadastre/issues/25
[#28]: https://github.com/TheDancingDeveloper-org/cadastre/issues/28

## v0.2.2

### Fixed

- **`lookup` resolves against observed evidence, not just `declared/`.**
  Cadastre returned `missing_entity` for infrastructure it had itself observed
  from a fresh collector run, and the message told the caller the catalog was
  wrong. The observation was retained the whole time, reachable only inside a
  `drift` dump large enough to exceed an MCP tool result limit. Resolution is
  now declared, then observed, then containment. An observed-only hit is
  labelled as one, carrying its source and `as_of` with `declared: false`, no
  `declared_at` and no relations — reachable, never promoted (DESIGN §1.3).
  The `missing_entity` message is unchanged for the case it was written for,
  and now also says that nothing observed the id either. ([#19])
- **A container inside a stack is reachable by the name a human uses.**
  `orchestrator-gitops` emits one entity per compose stack, which is the right
  altitude, but the constituent names survived only inside an attribute block
  nothing indexed — so `lookup loki` failed even though `grafanaloki` was
  known. Any `x-*` block listing mappings with a `name` is now indexed as
  member names. No plugin key is special-cased, no value is interpreted, and
  the answer is the containing entity marked as a containment hit, never a new
  entity. ([#19])
- **An unattributable host is stated rather than left empty.** A GitOps repo
  does not know its deployment target, so `runs_on` was empty for every
  observed service — which compares as agreement with a declared host rather
  than as a gap, and made "what runs on this host?" unanswerable from
  observation. `orchestrator-gitops` now records `host_attribution: unknown`
  in its `x-orchestrator` block and warns how many stacks it could not place,
  and `lookup <host>` reports both what collectors attributed to that host and
  how many observations could not be attributed at all. Guessing a host from a
  directory name stays refused. ([#19])

[#19]: https://github.com/TheDancingDeveloper-org/cadastre/issues/19

## v0.2.1

### Added

- **The Manifest module**, an opt-in work register, off unless a catalog's
  `modules.yaml` enables it. It adds seven entity kinds (`work_item`,
  `work_initiative`, `work_link`, `forge_item`, `markdown_finding`,
  `repo_checkout`, `revision_check`), the `cadastre manifest
  brief|projects|backlog|next|why|drift|repo` subcommand, `/manifest/*` HTTP routes,
  `manifest_*` MCP tools on stdio and Streamable HTTP, and capability-gated GUI
  navigation. Work items are catalog-authoritative and forge items are
  source-authoritative; `work_link` joins them and drift reports the
  disagreement without picking a side. Nothing in it can write to a forge.
  [MANIFEST.md](MANIFEST.md) is the design; it marks which parts of that design
  are shipped and which are not built yet.
- An **active entity registry** and `modules.yaml`, so a module contributes
  kinds, relations, schema, routes, and tools by configuration rather than by
  what happens to be installed. With no module enabled, the JSON Schema,
  OpenAPI document, CLI help, HTTP routes, MCP tool list, and `brief` output
  are byte-identical to a build without the module.
- A database that holds module-owned rows records that durably. An application
  with the module disabled still serves base reads but refuses catalog writes,
  export, and import, naming the fix, so dormant module data cannot be silently
  dropped.
- Three read-only work collectors, registered only while the module is enabled:
  `work-markdown` (bounded task-list findings from named files),
  `work-git` (checkout state read from Git's on-disk format, never by invoking
  `git`), and `work-github` (fully paginated issues and pull requests under a
  credential separate from `forge-github`'s).
- **The MCP write surface** — `add`, `update`, `annotate`, `accept`,
  `leave_contested`, `acknowledge` — mirroring the HTTP write routes through
  the same write gate. Off by default; listed only for an authenticated
  principal holding `catalog.write`. `delete` is deliberately not exposed.
  `principal` is never a tool argument: it comes from authentication.
- `cadastre load --from <catalog>` reloads a corrected `declared/` tree into a
  live catalog in one audited transaction, preserving annotations, with
  `--dry-run`. It is the missing half of `export`/`import` and the only in-band
  fix for a field the per-entity write gate refuses because a source owns it.
- `declared/policy/replication.yaml` describes intended secret replication
  paths, so `drift` can distinguish a contracted difference from two stores
  that were never meant to agree.
- A `version` MCP tool on both transports, reporting `application_version`,
  `catalog_format_version`, `observed_format_version`,
  `minimum_client_version`, and `release_url`. `/version` over HTTP reports the
  same fields; `name` and `version` are unchanged.
- `cadastre-mcp-remote` checks that version once at startup and writes a single
  line to stderr if it is older than the server's `minimum_client_version`.
  Version skew never fails startup, and a server without the tool is not an
  error.
- Releases publish `X.Y.Z`, `X.Y`, and `latest` as aliases of the immutable
  `sha-<commit>` tag, all resolving to the same signed digest, so registry
  watchers have something to track.
- `DEPLOYMENT.md` §7.1 documents the upgrade procedure: backup, pull digest,
  verify signature and attestations, compare attested formats against the
  database on disk, start, readiness, rollback.
- `examples/renovate.json5` keeps a digest-pinned `compose.production.yaml`
  mechanically updatable.
- The release pipeline publishes the already-smoke-tested wheel and sdist to
  PyPI, last, after every other gate — so `uv tool install cadastre` and
  `uv tool upgrade cadastre` describe a path that exists.

### Changed

- `manifest brief` no longer carries the register in its payload. It was
  documented as the compressed session preamble, and its JSON projection
  embedded every ranked work item with no limit — 157,967 characters on a
  register of 444 open items, which exceeded MCP client result limits and
  failed the call outright. The command every agent is told to run first was
  the one most likely to fail, and it failed where the agent had the least
  context to recover. `brief` is now counts and confidence, which is what the
  documentation always described; `backlog` and `next` serve item lists and
  have taken a bounded `limit` all along.

- `orchestrator-gitops` dates its evidence by the checkout it read, not by the
  run that read it. `as_of` is now the resolved commit's committer date
  (falling back to when HEAD last moved locally), and `extra.checkout` records
  the commit, branch and which of the two the age came from. Nothing fetches
  the clone, so the previous run-time stamp reported an arbitrarily old tree as
  fresh, and a scheduled collection reset the TTL clock while the data stood
  still. The existing staleness rule now does the right thing unchanged: a
  checkout older than the source's TTL is stale. A directory that is not a
  readable checkout keeps the run time and says so in a warning.

- **`DEPLOYMENT.md` now documents how the containerised collector gets run.**
  The compose stack defines `cadastre-collector` as a profiled, run-to-completion
  job and contains nothing that would ever start it, while
  `examples/collector/` only solves scheduling for a host install — so a stack
  deployed as documented was configured to collect and never did, silently.
  Section 8 gives the invocation, cron/systemd/Kubernetes recipes, why one shot
  per run is what keeps the credential-minting entrypoint's tokens short-lived,
  and how to verify a first successful run. The upgrade checklist now asks
  whether anything still collects. Documentation only; no behaviour changed.
- `src/cadastre/__init__.py` is the single source of truth for the version.
  The Streamable HTTP `serverInfo`, the outbound MCP `clientInfo`, the OpenAPI
  document, both image labels, the release metadata document, and the GUI
  artifact name are now derived from it rather than restating it.
  `tests/test_version_identity.py` fails with a precise list of any file that
  disagrees.
- `scripts/release-gates.sh` fails a release whose `vX.Y.Z` tag does not match
  the declared version and the built wheel, before anything is pushed or
  signed.
- `release-compatibility.json` moved to `src/cadastre/` so it ships inside the
  wheel and the running server can answer from it.

### Fixed

- **The MCP surface no longer disagrees with its own schema.** The transport
  rejected an explicit `null` for every optional argument while the published
  schema advertised those arguments as nullable with a `null` default and the
  core accepted `None`, so a client that materialises defaults rather than
  omitting absent keys was refused for sending exactly what it was told to
  send. `check` also never published the four `kind` values it accepts, so the
  only way to discover the set was to send a wrong one and read the error;
  together the two meant a client following only the published schema could
  not call `check` at all. Argument types are now decided in one place that
  both the schema generator and the transport validator read, and the `kind`
  enum is generated from the parser registry, so a new parser cannot be added
  without the schema following it. The OpenAPI document for `POST /check`
  carries the same enum.
- **`/health/ready` can now detect stale observations.** `observed_freshness`
  counted sources and how many failed at their last recorded attempt, but never
  compared `as_of + ttl_seconds` against now, so a collector that stopped
  running entirely left readiness reporting `ok` indefinitely — observed on a
  live instance five days stale against a 24h TTL, with every query answered by
  that same instance correctly reporting eight of nine sources as stale. It now
  reports `stale_sources` and `oldest_as_of` and degrades lifecycle on
  staleness as it already did on failure, reusing the TTL evaluation the query
  path performs rather than repeating it. A stale catalog still serves reads
  while announcing that it is stale.

### Removed

- The ungated publish and deploy jobs from `.github/workflows/publish.yml`,
  which pushed images on every commit to `main` with no tag gate, no
  vulnerability gate, and no signing. Deployment belongs in ops.
- `.woodpecker/`. Both files claimed authority — one over merges, one over
  releases — and neither had ever run: Woodpecker has no `cadastre` repository.
  The release gates (`scripts/release-gates.sh`, unchanged) now run from
  `.github/workflows/release-images.yml` on a `v*` tag, where CI actually
  executes, with keyless signing bound to the workflow identity. Any document
  still naming `.woodpecker/production.yaml` as the authoritative pipeline
  means that gate script.

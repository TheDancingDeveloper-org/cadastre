# Using Cadastre

This guide covers local installation, catalog basics, and the command surface.
See [DEPLOYMENT.md](DEPLOYMENT.md) for a persistent or remotely accessible
installation, and [SECURITY.md](SECURITY.md) before exposing a listener.

## Install

Cadastre requires Python 3.11 or newer.

```bash
uv tool install cadastre
cadastre --version
```

`pipx install cadastre` is an equivalent option. MCP clients and servers use the
package extras documented in [AGENT-CLIENT.md](AGENT-CLIENT.md).

Upgrade with `uv tool upgrade cadastre`. If you use `cadastre-mcp-remote` as a
stdio bridge, it checks once at startup whether it is older than the server's
minimum supported client and writes a single line to stderr if it is. It never
refuses to start over version skew.

## Try the example catalog

The repository includes a fictional catalog under `examples/catalog`. Nothing
in it points to a real estate.

```bash
cadastre --catalog examples/catalog brief
cadastre --catalog examples/catalog context-for \
  "an internal worker that needs a GPU"
```

To check a proposed Compose file:

```bash
cadastre --catalog examples/catalog check compose.yaml --kind compose
```

## Start a live catalog

A live installation is an initialized data directory containing separate
SQLite databases for declared catalog data and observed evidence.

```bash
cadastre init --data-dir ./cadastre-data --empty
cadastre status --data-dir ./cadastre-data --json
cadastre brief --data-dir ./cadastre-data
```

Use `cadastre import` to load a bundle and `cadastre export` to create a
deterministic, reviewable bundle. File-tree catalogs such as the example remain
useful as fixtures and import sources; they are not silently converted to live
runtime stores.

## Commands

### Asking questions

| Command | Purpose |
|---|---|
| `brief` | Summarize the estate. Call it once at the start of a session. |
| `context-for <intent>` | Return relevant candidates, exclusions, conventions, and conflicts. |
| `check <artifact>` | Check a proposed Compose, ingress, pipeline, or grants file. |
| `lookup <id>` | Show one entity and its relationships. `lookup tag:<tag>` lists declared entities carrying a tag. |
| `search <words>` | Rank declared and observed entities and secrets by words (MCP: `lookup(query=...)`). |
| `credential-for <service> [action]` | Rank the secret(s) needed to act on a service, with project id and a manifest line. |
| `access <host>` | How to connect to a host (id or alias): login user, credential reference and manifest line, path (network, address, tailnet/LAN), Tailscale SSH, skill. Facts the catalog does not declare are listed under Missing, never guessed. The user, Tailscale SSH and skill come from host tags `ssh-user:NAME`, `tailscale-ssh` and `skill:NAME`; the credential is a secret whose id or reference carries the host id. |
| `product [name]` | The generated product/system index: product -> repos -> k8s app -> domains -> Vogt project -> docs -> upstreams, derived on each call (nothing stored). Membership comes from tags `product:NAME`, `system:NAME`, `vogt-project:NAME`, `doc:URL`, `upstream:URL`, `k8s-app:NS/NAME`, widened along repo -> service -> endpoint -> domain and repo -> pipeline/topology; mirror remotes are upstreams. Undeclared links are listed under Missing. Link stack-docs to this. |
| `dns-chain <hostname>` | Check record -> ingress edge -> node -> service from collected evidence. |
| `secret-describe <ref>` | A secret's location, value shape, version, and consumers — never its value. |
| `question <id>` | Answer one explicit operational migration question. |
| `drift` | Show where declarations and observations disagree. |
| `observations` | Show retained collector evidence that has no entity form. |
| `stale` | Show stale, unverified, and contested information. |

### Finding things by words

An id is not what an agent usually has. `lookup` over MCP takes either an
exact `entity_id` or free-text `query`; with `query` it returns ranked
candidates across declared and observed entities, merging a declared secret
with the collector's observation of the same reference:

```text
MCP:  lookup(query="infisical api key")
      credential_for(service="forgejo", action="deploy")
      dns_chain(hostname="app.example.com")
      secret_describe(ref="HOMELAB_INFISICAL_API_KEY")
API:  GET /search?query=komodo+api+key
      GET /credential-for?service=forgejo&action=deploy
      GET /dns-chain?hostname=app.example.com
      GET /secret-describe?ref=HOMELAB_INFISICAL_API_KEY
```

Every secret hit carries `store`, `project_id`, `project_slug`,
`environment`, `path`, `server`, and a ready agent-auth manifest line
(`VAR PROJECT_ID SECRET_NAME [flags]`, flags from `optional`, `ondemand`,
`writable`). The project id comes from the secrets collector's
`x-secret-store` evidence, falling back to the source's `workspace_id` when
the configuration is visible to the serving process. Results are ranked
candidates, not an identification: confirm project and environment before
using one.

`secret_describe` adds the value's *shape* — length, bytes, line count,
newline and carriage-return counts, control characters, leading/trailing
whitespace, whether it parses as JSON and as what — plus version,
`updated_at`, `created_at`, last rotation, and consumers (declared
`consumes_secret`, and observed stacks whose compose files interpolate the
secret's name). The shape is computed by the secrets collector inside its own
process from the value its list call already returns; the value itself is
dropped there and never reaches the catalog, the query layer, or an answer. A
secret with raw newlines is reported with a plain-language problem ("a .env
line or KEY=VALUE manifest will truncate or split it"). The shape is as fresh
as the last `collect`.

`dns_chain` follows A/AAAA/CNAME records (including a covering wildcard) from
the DNS collector and declarations, maps each address to the host that owns
it (endpoint addresses, host `x-*.addresses` evidence such as
`x-tailscale`), and compares that with what the hostname should reach: the
endpoint that publishes it, the ingress it is `fronted_by`, and the node its
service runs on. Findings include `points_at_workload` ("proxied hostname X
points at workload node N instead of the ingress edge"), `wrong_ingress`,
`points_elsewhere`, `upstream_mismatch`, `unknown_address`, `no_record` and
`declared_observed_differ`; the verdict is `ok`, `unverified`, or `mismatch`
(CLI exit 1). It is catalog-only: nothing is resolved live, so a LAN
split-horizon or wildcard zone is outside what it can see — compare a public
resolver with the LAN resolver when that matters. An ingress is any service
some endpoint is `fronted_by`, or one tagged `ingress`, `edge` or
`reverse-proxy`; an edge host runs one, or has role or tag `edge`.

`lookup tag:<tag>` (MCP `lookup(entity_id="tag:llm")`, HTTP
`GET /lookup/tag:llm`) answers the capability question `context_for` does not:
it lists every *declared* entity carrying that tag, with the field that
locates it (`runs_on`, `ref`, `address`, `role`) and its notes quoted as data.
`--kind` narrows it. An unused tag is an honest empty answer, not a missing
entity. `brief` shows each service's tags for the same reason.

Malformed MCP calls are answered with the required and accepted arguments, a
"did you mean" for common misnamings (`context_for(query=...)` -> `intent`),
and a working example call.

### Changing the map

| Command | Purpose |
|---|---|
| `add`, `update`, `delete` | Make a gated, audited catalog edit. |
| `annotate` | Add catalog-owned facts to an observed entity. |
| `accept`, `leave-contested` | Resolve a contest, or record that it stands. |
| `acknowledge` | Defer a contest until a stated date, with a reason. |

#### Declaring a third-party provider

A vendor the estate calls but does not run (an LLM API, a SaaS endpoint) is a
host with role `external`. No collector can ever reflect it, so it is
catalog-authored: `add`, `update` and `delete` are allowed for the host, a service that
runs on it, and that service's endpoints, while the same kinds on estate hosts
stay refused. Placement always excludes it ("third-party provider; not a
placement target"). The secret stays owned by the secret store; name its ref
in the service notes and `lookup <SECRET_NAME>` resolves the observed entry.

```text
add host      {"id": "theclawbay", "role": "external",
               "reachable_from": ["internet"], "tags": ["llm"]}
add service   {"id": "theclawbay-api", "runs_on": "theclawbay",
               "tags": ["llm", "openai-compatible"],
               "notes": "Models ... Status ... Key infisical://apps/prod/NAME"}
add endpoint  {"id": "theclawbay-https", "service": "theclawbay-api",
               "network": "internet", "address": "api.theclawbay.com",
               "port": 443, "protocol": "https"}
```

Leave the service's `expose` unset: exposure tiers describe what *we*
publish. Capabilities live in tags and notes until a rule needs a field.
Find them all with `lookup tag:llm`.

### Collecting and configuring

| Command | Purpose |
|---|---|
| `collect` | Run configured read-only collectors. |
| `sources` | List configured sources and their `plugin.info` handshake. |
| `plugins` | List registered plugins and their active state. |
| `fmt` | Canonicalize a file-tree catalog. |
| `schema` | Print JSON Schema, or OpenAPI with `--openapi`. |

### Running the catalog

| Command | Purpose |
|---|---|
| `init` | Initialize an empty SQLite catalog, or one from a bundle. |
| `status` | Show revision, format version, and whether the catalog is empty. |
| `integrity-check` | Check both SQLite databases. |
| `migrate` | Run approved forward migrations. |
| `backup`, `restore` | Take and restore a transaction-consistent copy. |
| `export`, `import` | Write and read a deterministic interchange bundle. |
| `load --from <catalog>` | Reload a corrected `declared/` tree into a live catalog. |
| `serve` | Start the HTTP API. |
| `mcp`, `mcp-http` | Start the MCP endpoint over stdio, or Streamable HTTP. |
| `security-check` | Check a network security profile without starting a listener. |

`manifest` is added by the optional module below.

Most commands accept `--json`. Exit code `0` means the command answered, `1`
means it found a requested policy or drift finding, and `2` means the invocation
or catalog was invalid.

`load` is the repair path when a `declared/` tree was wrong and a live catalog
has already accepted it — the missing half of `export`/`import`. It replaces the
declared catalog wholesale from the tree in one audited transaction stamped with
`--principal` and `--reason`. Two things follow from that. It is deliberately
not the per-entity write gate, so it can correct a field the gate would refuse
because a source owns it; and annotations survive, because they are catalog
edits with no representation in `declared/`. Run `--dry-run` first: it reports
what would be added, removed, and updated, and writes nothing.

## Collect observed evidence

Copy `examples/plugins.sample.yaml` to the configured plugin location and run
collection on the host that has the required read-only access:

```bash
cadastre collect --data-dir ./cadastre-data
```

The query server does not need collector credentials. Nothing schedules
collection for you: the systemd example under `examples/collector/` is the host
install, and section 8 of [DEPLOYMENT.md](DEPLOYMENT.md) is the same job for the
containerised stack.

Secret collectors return references and existence only. They never read or
return values. Without a replication contract, drift still shows pairwise store
differences as non-actionable inventory; `drift --exit-code` does not fail on
them. To describe an intentional replication path, add
`declared/policy/replication.yaml` with explicit source and target stores plus
optional glob `selectors` or exact source-to-target `mappings`:

```yaml
replication:
- source: secrets-manager
  target: ci-store
  selectors:
  - /prod/ci/*
- source: forge-secrets
  target: ci-store
  mappings:
    DEPLOY_TOKEN: FORGE_DEPLOY_TOKEN
```

Once contracts exist, only their store relationships and selected names are
compared. Contracted differences are actionable; unrelated store contents
remain outside replication drift. Store names must match collector output,
selectors use shell-style globs, and mappings contain reference names only.

## Optional modules

A **module** is different from a plugin: it adds entity kinds and query logic to
the core, not just an integration. Modules are off unless a catalog turns one on,
and activation is configuration — never the side effect of having installed a
package.

`manifest` is the only module today. It is a work register: catalog-owned work
items, initiatives, and links to forge issues and pull requests, joined against
collected Markdown task lists, Git checkout state, and GitHub issue/PR evidence.
It never writes to a forge.

Enable it with a `modules.yaml` beside the databases in the data directory, or
under `declared/` in a file-tree catalog — the same two locations
`plugins.yaml` uses:

```yaml
modules:
  manifest:
    enabled: true
```

That adds seven entity kinds (`work_item`, `work_initiative`, `work_link`,
`forge_item`, `markdown_finding`, `repo_checkout`, `revision_check`), the
`cadastre manifest` subcommand, `/manifest/*` HTTP routes, `manifest_*` MCP
tools, and Manifest navigation in the GUI. With the file absent or
`enabled: false`, none of that exists on any surface and the JSON Schema,
OpenAPI document, CLI help, and `brief` output are byte-identical to a build
without the module.

| Command | Purpose |
|---|---|
| `manifest brief` | The register, compressed: counts and confidence, not contents. The module's session preamble, and bounded regardless of register size. |
| `manifest projects` | One row per declared repository, including empty backlogs, checkout liveness, and unmatched checkout findings. |
| `manifest backlog` | Ranked work, filtered by `--state`, `--initiative`, `--repo`, bounded by `--limit`. |
| `manifest next` | The top eligible, unblocked items. |
| `manifest why <id>` | Every contribution to one item's score, and the arithmetic. |
| `manifest drift` | Where declared work and collected forge/Markdown evidence disagree. |
| `manifest repo <name>` | Work, checkouts, and drift for one repository. |

Work items are **catalog-authoritative**: priority, ordering, dependencies,
effort, and initiative membership are your intent, edited through the ordinary
`add`/`update`/`delete` gate. Forge issues and pull requests are
source-authoritative evidence and cannot be invented by a catalog write.
`work_link` joins the two rather than pretending they are one record, and drift
reports the disagreement without ever picking a side.

Once a catalog holds Manifest rows it records that durably. A build with the
module disabled can still serve base reads, but refuses catalog writes, export,
and import, naming `modules.yaml` as the fix — so a disabled module can never
silently drop your work data.

Ranking today uses declared inputs only (priority, initiative weight, age, and
how many open items an item blocks) and reports its confidence as
`declared-only`. [MANIFEST.md](MANIFEST.md) marks which parts of its design are
shipped and which are not yet built; read it before depending on a Manifest
answer.

Collector configuration for `work-markdown`, `work-git`, and `work-github` is in
[BUILTIN_PLUGINS.md](BUILTIN_PLUGINS.md). Those three plugins register only
while the module is enabled.

### Migrating a planning register

Cadastre does not scan, extract, reconcile, rewrite, or delete workspace
Markdown. The migration is an operator-owned review:

1. Declare every repository externally; the id must match `work_item.repo` and
   each configured `work-git` checkout's `repo`.
2. Extract and review source lines outside Cadastre. Accepted items include one
   or more `origin` records with workspace-relative `path`, positive `line`,
   lowercase SHA-256 `digest`, and non-empty extraction `run`.
3. Write through authenticated API/MCP `add`/`update`. `load` is only an
   optional reviewed bulk interchange path, not a migration command.
4. Read records through API/MCP `lookup`, or `cadastre export --output DIR`
   and `DIR/declared.json`. Compare the exact multiset of
   `(path, line, digest, run)` origin records with the external extraction; a
   dropped source record must fail reconciliation.
5. Delete source files only after reconciliation succeeds, then retire the
   `work-markdown` source so the old Markdown is no longer treated as current.

## Remote and AI-agent access

Use the ordinary HTTP API for scripts and the GUI. Use the `/mcp` Streamable
HTTP endpoint for MCP clients; `/brief` is not an MCP transport. Remote listeners
require an explicit secure deployment profile, authentication, and reviewed
network exposure.

Start every agent session with `brief`, then call `context_for` with the current
intent. Read provenance and trust state on every answer, report stale,
unverified, or contested data before relying on it, and honor the exclusions
returned by `context_for`.

Before committing a deployment artifact, call `check`. A rejected candidate or
write is a result to report, not an invitation to bypass policy.

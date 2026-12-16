"""`cadastre product` — the generated product/system index.

A *product* is something the estate ships; a *system* groups products. Neither
is a stored entity: both are derived on every call from the declared and
collected catalog (ops GitOps topologies, services, forge repos), so there is
no second copy to drift. The answer links

    product -> repos -> k8s app -> domains -> Vogt project -> docs -> upstreams

and is meant to be the single ecosystem index that stack-docs links to.

Membership is declared with tags (a field needs a question, and this is that
question; see USING-CADASTRE.md), then widened along existing relations:

* `product:NAME`      this entity belongs to product NAME
* `system:NAME`       the product belongs to system NAME
* `vogt-project:NAME` the Vogt project that tracks the product
* `doc:URL`           a documentation page (e.g. in stack-docs)
* `upstream:URL`      an upstream project the product tracks
* `k8s-app:NS/NAME`   a Kubernetes app, when no topology names it

A tagged repo pulls in its services, pipelines and topologies; a tagged
service pulls in its endpoints; an endpoint pulls in the domains that resolve
to it. Mirror remotes and `mirror_from` repos are reported as upstreams. A
link the catalog does not declare is named under Missing, never guessed.
"""

from __future__ import annotations

from typing import Any

from cadastre.cli.session import Session
from cadastre.core import model
from cadastre.core.errors import MissingEntityError
from cadastre.render.document import Bullets, Document, Section, Table

PRODUCT = "product:"
SYSTEM = "system:"
VOGT = "vogt-project:"
DOC = "doc:"
UPSTREAM = "upstream:"
K8S = "k8s-app:"
_LINKS = (
    ("vogt_projects", "Vogt project"),
    ("docs", "docs"),
    ("upstreams", "upstreams"),
    ("k8s_apps", "k8s app"),
    ("domains", "domains"),
    ("repos", "repos"),
)


def _values(entity: model.Entity, prefix: str) -> list[str]:
    return [
        t[len(prefix) :] for t in entity.tags if t.startswith(prefix) and t != prefix
    ]


def _all(session: Session) -> list[tuple[str, model.Entity]]:
    return [
        (kind, entity)
        for kind in session.catalog.entities
        for entity in session.catalog.all(kind)
    ]


def build_products(session: Session) -> dict[str, dict[str, Any]]:
    """Every product, as plain data keyed by name."""
    catalog = session.catalog
    members: dict[str, set[tuple[str, str]]] = {}

    def add(name: str, kind: str, ident: str) -> bool:
        bucket = members.setdefault(name, set())
        if (kind, ident) in bucket:
            return False
        bucket.add((kind, ident))
        return True

    for kind, entity in _all(session):
        for name in _values(entity, PRODUCT):
            add(name, kind, entity.id)

    changed = True
    while changed:  # widen along relations until nothing new is pulled in
        changed = False
        for name, found in list(members.items()):
            repos = {i for k, i in found if k == "repo"}
            services = {i for k, i in found if k == "service"}
            endpoints = {i for k, i in found if k == "endpoint"}
            for svc in catalog.services:
                if svc.repo in repos or svc.id in services:
                    changed |= add(name, "service", svc.id)
                    services.add(svc.id)
            for pipe in catalog.pipelines:
                if pipe.repo in repos:
                    changed |= add(name, "pipeline", pipe.id)
            for topo in catalog.deployment_topologies:
                if topo.repo in repos:
                    changed |= add(name, "deployment_topology", topo.id)
            for ep in catalog.endpoints:
                if ep.service in services:
                    changed |= add(name, "endpoint", ep.id)
                    endpoints.add(ep.id)
            for dom in catalog.domains:
                if dom.resolves_to in endpoints:
                    changed |= add(name, "domain", dom.id)

    products: dict[str, dict[str, Any]] = {}
    for name in sorted(members):
        found = members[name]
        entities = [
            (k, e) for k, i in sorted(found) if (e := catalog.get(k, i)) is not None
        ]
        record: dict[str, Any] = {
            "name": name,
            "kind": "product",
            "systems": sorted({v for _, e in entities for v in _values(e, SYSTEM)}),
            "repos": sorted(i for k, i in found if k == "repo"),
            "services": sorted(i for k, i in found if k == "service"),
            "pipelines": sorted(i for k, i in found if k == "pipeline"),
            "k8s_apps": sorted(
                {
                    f"{e.target}"
                    for k, e in entities
                    if isinstance(e, model.DeploymentTopology)
                    and "k8s" in e.target_kind.lower()
                    and e.target
                }
                | {v for _, e in entities for v in _values(e, K8S)}
            ),
            "domains": sorted(
                {d.name or d.id for k, d in entities if isinstance(d, model.Domain)}
            ),
            "vogt_projects": sorted({v for _, e in entities for v in _values(e, VOGT)}),
            "docs": sorted({v for _, e in entities for v in _values(e, DOC)}),
            "upstreams": sorted(
                {v for _, e in entities for v in _values(e, UPSTREAM)}
                | {
                    r.url
                    for _, e in entities
                    if isinstance(e, model.Repo)
                    for r in e.remotes
                    if r.role == "mirror"
                }
                | {
                    e.mirror_from
                    for _, e in entities
                    if isinstance(e, model.Repo) and e.mirror_from
                }
            ),
        }
        record["missing"] = [label for key, label in _LINKS if not record[key]]
        products[name] = record
    return products


def product(session: Session, name: str | None = None) -> Document:
    """One product's links, or (no name) the index of systems and products."""
    products = build_products(session)
    if name:
        want = name.strip().lower()
        chosen = products.get(want) or next(
            (p for n, p in products.items() if n.lower() == want), None
        )
        if chosen is None:
            known = ", ".join(products) or "(none; tag entities `product:NAME`)"
            raise MissingEntityError(f"no product {name!r}. Known: {known}")
        return _one(session, chosen)
    systems: dict[str, list[str]] = {}
    for p in products.values():
        for s in p["systems"] or [""]:
            systems.setdefault(s, []).append(p["name"])
    rows = tuple(
        (
            p["name"],
            ", ".join(p["systems"]) or "-",
            ", ".join(p["repos"]) or "-",
            ", ".join(p["k8s_apps"]) or "-",
            ", ".join(p["domains"]) or "-",
            ", ".join(p["vogt_projects"]) or "-",
            str(len(p["missing"])),
        )
        for p in products.values()
    )
    return Document(
        title="cadastre product",
        sections=(
            Section(
                "Products",
                (
                    Table(
                        (
                            "product",
                            "system",
                            "repos",
                            "k8s app",
                            "domains",
                            "vogt",
                            "missing",
                        ),
                        rows,
                        empty_note="(no entity is tagged `product:NAME`)",
                    ),
                ),
                note="Generated from the catalog on each call; not stored.",
            ),
        ),
        provenance=session.provenance(),
        data={
            "products": list(products.values()),
            "systems": [
                {"name": s, "products": sorted(ps)}
                for s, ps in sorted(systems.items())
                if s
            ],
        },
    )


def _one(session: Session, p: dict[str, Any]) -> Document:
    def row(label: str, key: str) -> tuple[str, str]:
        return (label, ", ".join(p[key]) or "-")

    sections = [
        Section(
            f"Product {p['name']}",
            (
                Table(
                    ("link", "value"),
                    (
                        ("system", ", ".join(p["systems"]) or "-"),
                        row("repos", "repos"),
                        row("services", "services"),
                        row("pipelines", "pipelines"),
                        row("k8s app", "k8s_apps"),
                        row("domains", "domains"),
                        row("Vogt project", "vogt_projects"),
                        row("docs", "docs"),
                        row("upstreams", "upstreams"),
                    ),
                ),
            ),
        )
    ]
    if p["missing"]:
        sections.append(
            Section(
                "Missing",
                (Bullets(tuple(f"{m}: not declared" for m in p["missing"])),),
                note="Named, not guessed. Tag the entity to close the gap.",
            )
        )
    return Document(
        title=f"cadastre product {p['name']}",
        sections=tuple(sections),
        provenance=session.provenance(),
        data=p,
    )

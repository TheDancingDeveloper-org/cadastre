"""product: generated product/system index from tags and existing relations."""

from __future__ import annotations

from dataclasses import replace

import pytest

from cadastre.cli.product import build_products, product
from cadastre.cli.session import Session
from cadastre.core import model
from cadastre.core.errors import MissingEntityError


def _tag(session: Session, kind: str, ident: str, *tags: str) -> None:
    entity = session.catalog.get(kind, ident)
    assert entity is not None
    session.catalog.entities[kind][ident] = replace(entity, tags=(*entity.tags, *tags))


def test_no_tags_means_no_products(session: Session) -> None:
    assert build_products(session) == {}
    assert product(session).data["products"] == []


def test_product_widens_along_relations_and_names_gaps(session: Session) -> None:
    _tag(
        session,
        "repo",
        "notes-api-repo",
        "product:notes",
        "system:apps",
        "vogt-project:notes",
        "doc:https://docs.example.invalid/notes",
    )
    data = product(session, "notes").data
    assert data["repos"] == ["notes-api-repo"]
    assert data["systems"] == ["apps"]
    assert data["vogt_projects"] == ["notes"]
    assert data["docs"] == ["https://docs.example.invalid/notes"]
    # the mirror remote and mirror_from are upstreams
    assert "https://public.example.invalid/example/notes-api.git" in data["upstreams"]
    repo = session.catalog.get("repo", "notes-api-repo")
    assert isinstance(repo, model.Repo)
    for svc in session.catalog.services:
        if svc.repo == "notes-api-repo":
            assert svc.id in data["services"]
    assert "k8s app" in data["missing"]
    assert "Vogt project" not in data["missing"]


def test_k8s_app_and_system_index(session: Session) -> None:
    _tag(
        session,
        "repo",
        "ops-repo",
        "product:ops",
        "system:platform",
        "k8s-app:vogt/engine",
    )
    doc = product(session)
    assert [p["name"] for p in doc.data["products"]] == ["ops"]
    assert doc.data["systems"] == [{"name": "platform", "products": ["ops"]}]
    assert product(session, "OPS").data["k8s_apps"] == ["vogt/engine"]


def test_unknown_product_is_refused(session: Session) -> None:
    with pytest.raises(MissingEntityError):
        product(session, "nope")

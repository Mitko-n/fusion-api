"""Validate bundled Fusion schema hashes and endpoint-registry path coverage."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "docs" / ".sophos_fusion_api_docs"
MANIFEST_PATH = SPEC_DIR / "schema_manifest.json"
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import fusion_api.endpoints as endpoints  # noqa: E402

_PATH_PARAM_RE = re.compile(r"\{[^}/]+\}")

# These differences were observed for the committed schema snapshot. Legacy
# entries are identified in endpoint docstrings; the others still need vendor
# documentation review before being declared supported or removed.
_KNOWN_ENUM_ONLY_ROUTES = frozenset(
    {
        "/account-health-check/v1/unsnooze",
        "/cases/v1/cases",
        "/cases/v1/cases/{}",
        "/cases/v1/cases/{}/detections",
        "/cases/v1/cases/{}/impacted-entities",
        "/cases/v1/cases/{}/mitre-attack-summary",
        "/common/v1/directory/admin-roles",
        "/detections/v1/detections",
        "/detections/v1/detections/{}",
        "/dns-protection/v2/internal-domains",
        "/email/v1/policies/rules",
        "/endpoint/v1/endpoints/{}/policy-summary",
        "/endpoint/v1/settings",
        "/firewall/v1/firewalls/{}/backups",
        "/firewall/v1/firewalls/{}/upgrades",
        "/firewall/v1/firmware-versions",
        "/live-discover/v1/queries",
        "/live-discover/v1/queries/categories",
        "/live-discover/v1/queries/categories/{}",
        "/live-discover/v1/queries/runs",
        "/live-discover/v1/queries/runs/{}",
        "/live-discover/v1/queries/runs/{}/endpoints",
        "/live-discover/v1/queries/runs/{}/results",
        "/tenants",
        "/xdr-query/v1/queries/categories",
        "/xdr-query/v1/queries/categories/{}",
        "/xdr-query/v1/queries/runs",
        "/xdr-query/v1/queries/runs/{}",
        "/xdr-query/v1/queries/runs/{}/results",
    }
)

# Routes present in the bundled OpenAPI specs that are intentionally not exposed
# as public endpoint enums:
# - /whoami/v1: used internally during OAuth discovery
# - /http-endpoint/v1/{}: Taegis HTTP ingest host path outside Sophos Central base URLs
_KNOWN_SPEC_ONLY_ROUTES = frozenset(
    {
        "/http-endpoint/v1/{}",
        "/whoami/v1",
    }
)


def _canonical_path(path: str) -> str:
    normalized = "/" + path.strip("/")
    return _PATH_PARAM_RE.sub("{}", normalized)


def _load_yaml_specs() -> tuple[list[dict[str, Any]], set[str]]:
    specs: list[dict[str, Any]] = []
    routes: set[str] = set()
    for path in sorted(SPEC_DIR.glob("*.yaml")):
        contents = path.read_bytes()
        document = yaml.safe_load(contents)
        info = document.get("info", {})
        specs.append(
            {
                "file": path.name,
                "kind": "openapi",
                "title": info.get("title"),
                "version": info.get("version"),
                "sha256": hashlib.sha256(contents).hexdigest(),
            }
        )
        for server in document.get("servers", []):
            base_path = urlparse(server.get("url", "")).path.rstrip("/")
            for route in document.get("paths", {}):
                routes.add(_canonical_path(f"{base_path}/{route.lstrip('/')}"))
    return specs, routes


def _manifest() -> dict[str, Any]:
    specs, _ = _load_yaml_specs()
    for path in sorted(SPEC_DIR.glob("*.graphql")):
        contents = path.read_bytes()
        specs.append(
            {
                "file": path.name,
                "kind": "graphql",
                "title": path.stem.replace("-", " "),
                "version": None,
                "sha256": hashlib.sha256(contents).hexdigest(),
            }
        )
    return {
        "source": "Sophos Central API specifications bundled with this repository",
        "source_url": "https://developer.sophos.com/",
        "retrieved_at": None,
        "note": "Versions are taken from OpenAPI info.version; hashes identify local files but do not prove upstream freshness.",
        "specifications": specs,
    }


def _endpoint_routes() -> set[str]:
    routes: set[str] = set()
    for name in endpoints.__all__:
        enum = getattr(endpoints, name)
        if name == "GraphQL":
            continue
        routes.update(_canonical_path(str(value)) for value in enum)
    return routes


def check_endpoint_coverage() -> bool:
    _, spec_routes = _load_yaml_specs()
    enum_routes = _endpoint_routes()

    # The context-aware /tenants enum is rewritten to one of these two routes.
    spec_tenants_routes = {"/partner/v1/tenants", "/organization/v1/tenants"}
    if spec_tenants_routes.issubset(spec_routes):
        enum_routes.discard("/tenants")

    enum_only = enum_routes - spec_routes
    spec_only = spec_routes - enum_routes
    unknown_enum_only = enum_only - _KNOWN_ENUM_ONLY_ROUTES
    unknown_spec_only = spec_only - _KNOWN_SPEC_ONLY_ROUTES

    print(
        f"Endpoint registry: {len(enum_routes)} routes checked; "
        f"{len(enum_only)} known route(s) lack bundled OpenAPI paths."
    )
    print(
        f"Bundled OpenAPI: {len(spec_routes)} routes checked; "
        f"{len(spec_only)} known internal-only route(s) are not public enums."
    )
    if enum_only:
        print("Known enum-only routes:")
        for route in sorted(enum_only):
            print(f"  {route}")
    if spec_only:
        print("Known spec-only routes:")
        for route in sorted(spec_only):
            print(f"  {route}")
    if unknown_enum_only or unknown_spec_only:
        print("ERROR: Unclassified schema/endpoint drift detected.")
        for route in sorted(unknown_enum_only):
            print(f"  enum-only: {route}")
        for route in sorted(unknown_spec_only):
            print(f"  spec-only: {route}")
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Check manifest hashes and endpoint coverage.")
    mode.add_argument("--update-manifest", action="store_true", help="Update the committed schema hash manifest.")
    args = parser.parse_args(argv)

    has_specs = SPEC_DIR.is_dir() and any(SPEC_DIR.glob("*.yaml"))
    if not has_specs:
        if args.update_manifest:
            print(
                f"ERROR: Cannot update manifest without local vendor API specifications in {SPEC_DIR.relative_to(REPO_ROOT)}."
            )
            return 1
        routes = _endpoint_routes()
        if not routes:
            print("ERROR: fusion_api.endpoints exported no routes.")
            return 1
        print(
            f"SKIP: Local vendor API specifications not present; verified {len(routes)} fusion_api.endpoints routes load cleanly."
        )
        return 0

    expected_manifest = json.dumps(_manifest(), indent=2, ensure_ascii=False) + "\n"
    endpoint_coverage_ok = check_endpoint_coverage()
    if args.update_manifest:
        if not endpoint_coverage_ok:
            print("ERROR: Resolve newly unclassified endpoint drift before updating the manifest.")
            return 1
        MANIFEST_PATH.write_text(expected_manifest, encoding="utf-8")
        print(f"Updated {MANIFEST_PATH.relative_to(REPO_ROOT)}")
    elif not MANIFEST_PATH.exists() or MANIFEST_PATH.read_text(encoding="utf-8") != expected_manifest:
        print(f"ERROR: {MANIFEST_PATH.relative_to(REPO_ROOT)} does not match the bundled specification files.")
        print("Review the schema changes, then run: python scripts/check_schemas.py --update-manifest")
        return 1
    else:
        print(f"OK: {MANIFEST_PATH.relative_to(REPO_ROOT)} matches bundled specification hashes.")

    return 0 if endpoint_coverage_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

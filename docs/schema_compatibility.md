# API Schema Compatibility and Updates

Endpoint definitions and tests are checked locally against 21 OpenAPI YAML documents and 12 GraphQL schema documents from the Sophos Fusion API Reference (vendor specification files and their local manifest are excluded from version control and not distributed in this repository). OpenAPI versions come from each file's `info.version`; some GraphQL files do not declare a version.

The local manifest makes schema changes visible and repeatable; it does **not** prove that the files are the latest Sophos-published schemas. Retrieval dates were not present in the original snapshot, so they are intentionally not invented. When refreshing from Sophos, record the retrieval date and official source URL in the pull request or accompanying provenance metadata.

## What matches today

The check compares normalized OpenAPI server/path routes against public REST `StrEnum` endpoint routes:

- 251 unique routes are declared in the OpenAPI paths.
- 277 unique public REST endpoint routes are checked (the context-aware `/tenants` alias is matched against partner and organization tenant routes).
- 28 endpoint routes are not present in those OpenAPI documents.
- 2 routes are schema-only and intentionally not exposed as public endpoint enums: `/whoami/v1` (used internally for OAuth identity discovery) and `/http-endpoint/v1/{}` (Taegis HTTP Ingest API on a separate ingest host).

The unmatched endpoint routes include APIs explicitly labelled legacy in the endpoint code (Cases, Detections, Live Discover, and XDR Query) and additional endpoint constants not represented by these exact schema paths. The current code cannot establish that the additional routes remain supported by Sophos. Verify those against current vendor documentation and supported service/firmware versions before relying on them.

The check verifies route coverage, not request/response schema compatibility, operation semantics, authorization scopes, GraphQL query behavior, or live service availability. The clients intentionally expose generic HTTP verbs, so an endpoint enum does not imply that every verb is valid for that route.

## If a vendor schema changes

Replacing a local schema file does not automatically change the client or endpoint enums.

1. Review the vendor source, declared version, retrieval date, and changes.
2. Run `python scripts/check_schemas.py --check`. It reports changed hashes and any unclassified paths.
3. If the schema adds a path, add/update the endpoint enum and relevant documentation/tests, or explicitly review and classify why it should remain schema-only.
4. If the schema removes a path, determine whether the enum is obsolete or the schema snapshot is incomplete. Do not remove constants solely to make the check pass.
5. Review changed methods, parameters, security, request/response schemas, pagination, and deprecations. Update client code/tests when behavior changes.
6. Once reviewed, run `python scripts/check_schemas.py --update-manifest` locally to refresh the manifest.
7. Run tests, Ruff, Pyright, and package build.

When vendor schemas are present locally, the checker verifies their hashes and route drift; new unclassified differences fail the check. The explicit current differences are an allowlist for this snapshot, not an assertion that the corresponding APIs are supported.

## Runtime effect of a schema refresh

The YAML/GraphQL documents are reference inputs, not loaded by the SDK at runtime. A schema-only edit changes no runtime behavior until corresponding source or documentation is changed. The `StrEnum` values and generic HTTP client determine the routes used at runtime. The checker helps surface drift but does not generate endpoint definitions or enforce payload schemas.

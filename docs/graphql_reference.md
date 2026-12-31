# GraphQL API Reference Catalog

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete reference of all **Queries** and **Mutations** defined across the 12 Sophos Fusion GraphQL schemas.

> For REST API endpoints and query parameters, see the separate **[REST API Endpoints Reference Catalog](endpoints_reference.md)**.

---

## Execution in `fusion-api`

Both `FusionClient` and `AsyncFusionClient` execute GraphQL operations via `client.post(GraphQL.TAEGIS, data={"query": ..., "variables": ...})` (`https://api.taegis.sophos.com/graphql`):

```mermaid
flowchart LR
    Caller["client.post(GraphQL.TAEGIS, data={query, variables})"] --> Headers["OAuth2 Bearer + X-Tenant-ID (or Partner/Org)"]
    Headers --> Transport["RetryTransport (httpx-retries, safe methods only, max_retries=5)"]
    Transport --> Endpoint["POST https://api.taegis.sophos.com/graphql"]
    Endpoint --> Response["JSON {data, errors}"]
```

```python
from fusion_api import FusionClient, GraphQL

with FusionClient(config_path="config.ini", profile="tenant") as client:
    result = client.post(
        GraphQL.TAEGIS,
        data={
            "query": """
            query GetCases($args: CasesArguments!) {
                cases(arguments: $args) {
                    totalCount
                    cases { id shortId title primaryStatus { name } }
                }
            }
            """,
            "variables": {"args": {"pagination": {"offset": {"page": 1, "perPage": 10}}}},
        },
    )
```

---

## Schema Overview

| Schema File | Queries | Mutations |
| :--- | :---: | :---: |
| `ai-defense-activity-v1.graphql` | 7 | 1 |
| `ai-defense-policy-v1.graphql` | 10 | 8 |
| `cases-v2.graphql` | 16 | 20 |
| `detections-v2.graphql` | 17 | 11 |
| `events-v1.graphql` | 1 | 0 |
| `identity-compromise-v1.graphql` | 8 | 6 |
| `identity-findings-v1.graphql` | 13 | 3 |
| `identity-posture-v1.graphql` | 4 | 0 |
| `identity-v1.graphql` | 24 | 16 |
| `live-endpoint-search-v1.graphql` | 9 | 10 |
| `search-v1.graphql` | 2 | 2 |
| `threat-timeline-v2.graphql` | 5 | 1 |

---

## 1. Queries

### `ai-defense-activity-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `activity` | `id: ID!` | `SecureAiActivity` | Get a single AI Defense activity event |
| `activities` | `filter: SecureAiActivityFilter`, `sort: SortInput`, `first: Int64`, `after: String`, `last: Int64`, `before: String` | `SecureAiActivityConnection!` | Paginated AI Defense activity feed |
| `appInventory` | `filter: SecureAIAppInventoryFilter`, `sort: SecureAIAppInventorySortInput`, `limit: Int64`, `offset: Int64` | `SecureAIAppInventoryPage!` | List discovered AI applications in tenant inventory |
| `userInventory` | `filter: SecureAIUserInventoryFilter`, `sort: SecureAIUserInventorySortInput`, `limit: Int64`, `offset: Int64` | `SecureAIUserInventoryPage!` | List users in AI Defense inventory |
| `userApps` | `userId: ID!`, `filter: SecureAIUserAppsFilter`, `sort: SecureAIUserAppsSortInput`, `limit: Int64`, `offset: Int64` | `SecureAIUserAppsPage!` | List AI applications used by a specific user |
| `inventorySummary` | `filter: SecureAIInventorySummaryFilter` | `SecureAIInventorySummary!` | Aggregate counts for AI apps and users |
| `secureAITenantSettings` | — | `SecureAITenantSettings` | Retrieve AI Defense tenant settings |

### `ai-defense-policy-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `policy` | `id: ID!` | `Policy` | Get a single AI Defense policy |
| `policies` | `filter: PolicyFilterInput`, `first: Int64`, `after: String` | `PolicyConnection!` | List AI Defense policies |
| `appSanctioning` | `appIds: [String!]!` | `AppSanctioningResult!` | Batch sanctioning status (`APPROVED`/`BLOCKED`/`WARNED`/`NOT_COVERED`) |
| `previewRuleTarget` | `conditions: [TargetConditionInput!]!`, `action: PolicyAction!` | `RuleTargetPreview!` | Preview matched apps for a single unsaved rule |
| `previewRuleTargets` | `rules: [RuleTargetInput!]!` | `[RuleTargetPreview!]!` | Sequence-aware preview across ordered rules |
| `starterTemplates` | — | `[StarterTemplate!]!` | List policy starter templates |
| `starterTemplate` | `key: String!` | `StarterTemplate` | Get a single policy starter template |
| `previewPolicyImpact` | `rules: [PolicyRuleInput!]!` | `PolicyImpactResult!` | Evaluate hypothetical ruleset against app catalog |
| `supportedEnforcementMechanisms` | — | `[EnforcementMechanism!]!` | List supported enforcement mechanisms |
| `secureAIPolicyActivityMetrics` | `timeFrame: SecureAITimeRange` | `SecureAIPolicyActivityMetrics!` | Policy activity metrics for a time frame |

### `cases-v2.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `case` | `arguments: CaseArguments!` | `Case` | Get a single case |
| `cases` | `arguments: CasesArguments!` | `Cases!` | List cases matching arguments |
| `caseEvidence` | `arguments: CaseEvidenceArguments!` | `CaseEvidence!` | Attached evidence for a case |
| `caseRule` | `arguments: CaseRuleArguments!` | `CaseRule` | Get an auto-case rule |
| `caseRules` | `arguments: CaseRulesArguments!` | `CaseRules!` | List auto-case rules |
| `caseTemplate` | `arguments: CaseTemplateArguments!` | `CaseTemplate` | Get an auto-case template |
| `caseTemplates` | `arguments: CaseTemplatesArguments!` | `CaseTemplates!` | List auto-case templates |
| `caseComments` | `arguments: CaseCommentsArguments!` | `CaseComments!` | All comments for a case |
| `caseTypes` | `arguments: CaseTypesArguments!` | `CaseTypes!` | Available case types |
| `casePrimaryStatuses` | `arguments: CasePrimaryStatusesArguments!` | `CasePrimaryStatuses!` | Available primary statuses |
| `caseSecondaryStatuses` | `arguments: CaseSecondaryStatusesArguments!` | `CaseSecondaryStatuses!` | Available secondary statuses |
| `casePrimaryVerdicts` | `arguments: CasePrimaryVerdictsArguments!` | `CasePrimaryVerdicts!` | Available primary verdicts |
| `caseSecondaryVerdicts` | `arguments: CaseSecondaryVerdictsArguments!` | `CaseSecondaryVerdicts!` | Available secondary verdicts |
| `caseSources` | `arguments: CaseSourcesArguments!` | `CaseSources!` | Available case sources |
| `caseFile` | `arguments: CaseFileArguments!` | `CaseFile` | Get a case file |
| `caseFiles` | `arguments: CaseFilesArguments!` | `CaseFiles!` | List case files |

### `detections-v2.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `alertsServiceRetrieveAlertsById` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve alerts by alert IDs |
| `alertsServiceRetrieveAlertsByHost` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve alerts by host IDs |
| `alertsServiceRetrieveAlertsByEntity` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve alerts by entity |
| `alertsServiceRetrieveAlertsByGroupKey` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve alerts by deduplication `group_key` |
| `alertsCountByTenant` | `in: AlertsCountByTenantInput!` | `AlertsCountByTenantResponse` | Alert counts per tenant |
| `alertsServiceSearch` | `in: SearchRequestInput` | `AlertsResponse` | Search alerts with CQL/QL |
| `alertsServicePoll` | `in: PollRequestInput` | `AlertsResponse` | Poll results for a `search_id` |
| `alertsServiceAggregateAlertsBySeverity` | `in: AggregateAlertsBySeverityInputInput` | `AlertsAggregateResponse` | Severity aggregates by `group_by` |
| `detectionRetrieveById` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve detections by IDs |
| `detectionRetrieveByHost` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve detections by host IDs |
| `detectionRetrieveByEntity` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve detections by entity |
| `detectionRetrieveByGroupKey` | `in: GetByIDRequestInput` | `AlertsResponse` | Retrieve detections by `group_key` |
| `detectionCountByTenant` | `in: AlertsCountByTenantInput!` | `AlertsCountByTenantResponse` | Detection counts per tenant |
| `detectionSearch` | `in: SearchRequestInput` | `AlertsResponse` | Search detections with CQL/QL |
| `detectionPoll` | `in: PollRequestInput` | `AlertsResponse` | Poll detection search results |
| `detectionAggregatesBySeverity` | `in: AggregateAlertsBySeverityInputInput` | `AlertsAggregateResponse` | Detection severity aggregates |
| `node` | `id: ID!` | `Node` | Relay-style node lookup by global ID |

### `events-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `events` | `input: EventsInput!` | `[Event]!` | Retrieve events by filter input (non-QL) |

### `identity-compromise-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `breaches` | `query: BreachesQuery! = {}`, `sorting: BreachesSorting! = {}`, `paging: BreachesPaging! = {}` | `BreachesResponse!` | Return compromised identities matching the query options |
| `breachesFacets` | `query: BreachesQuery! = {}` | `BreachesFacets!` | Aggregated facet counts for breach queries in the current tenant |
| `identityCompromiseMetrics` | `input: IdentityCompromiseMetricsQuery! = {}` | `IdentityCompromiseMetrics!` | Retrieve identity compromise metrics |
| `identityCompromiseMonitoredDomains` | — | `[String!]!` | Currently monitored domains *(deprecated — use `identityCompromiseDomains`)* |
| `availableIdentityCompromiseDomains` | `limit: Int! = 25` | `[PotentialCompromiseDomain!]!` | Domains available for compromise monitoring *(deprecated — use `identityCompromiseDomains`)* |
| `identityCompromiseDomains` | `input: IdentityCompromiseDomainsQuery! = {}` | `IdentityCompromiseDomainsResponse!` | List domains available and configured for compromise monitoring |
| `vipInfo` | `externalId: String!` | `VIP` | Get VIP monitoring metadata for an identity (`null` if not a VIP) |
| `vipInfos` | `query: VIPsQuery!` | `VIPsQueryResponse!` | List VIP monitoring metadata for multiple identities |

### `identity-findings-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `findings` | `query: FindingsQuery! = {}`, `sorting: FindingsSorting! = {}`, `paging: FindingsPaging! = {}` | `FindingsQueryResponse!` | List tenant identity/posture findings |
| `findingFacets` | `query: FindingsQuery! = {}` | `FindingFacetsResponse!` | Aggregated facet counts for findings |
| `finding` | `id: ID!` | `Finding` | Get a specific finding by ID |
| `findingHistory` | `id: ID!` | `FindingHistoryResponse!` | Retrieve change history for a finding |
| `checkFindingsCount` | `query: ChecksQuery! = {}`, `paging: FindingsPaging! = {}` | `CheckFindingsCountResponse!` | List security checks sorted by cumulative finding severity |
| `checks` | `query: ChecksQuery! = {}`, `sorting: ChecksSorting! = {}`, `paging: FindingsPaging! = {}` | `ChecksQueryResponse!` | List posture security checks |
| `checkFacets` | `query: ChecksQuery! = {}` | `CheckFacetsResponse!` | Aggregated facet counts for checks |
| `check` | `id: ID!` | `Check` | Get a specific check by ID |
| `checkHistory` | `id: ID!` | `CheckHistoryResponse!` | Retrieve change history for a check |
| `findingOverallRisk` | `module: CheckModule!`, `source: FindingSourceInput` | `FindingOverallRisk!` | Current overall risk score for a module and optional source |
| `findingOverallRiskOverTime` | `module: CheckModule!`, `timeRange: FindingRiskOverTimeInput!`, `source: FindingSourceInput` | `FindingRiskOverTime!` | Overall risk score trend over time |
| `findingsChanged` | `query: FindingsChangedInput!`, `sorting: FindingsSorting! = {}`, `paging: FindingsPaging! = {}` | `FindingsQueryResponse!` | Findings whose state changed within a time range |
| `findingFacetsByPrimaryReferences` | `input: FindingFacetsByPrimaryReferencesInput!` | `[PrimaryReferenceFindingsFacets!]!` | Batched facet-group counts per primary reference (max 1000) |

### `identity-posture-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `identityPosture` | `type: IdentityPostureReportType!`, `provider: ID` | `IdentityPostureReportResult!` | Get the cached posture report for a configured identity provider |
| `identityPostures` | `provider: ID` | `[IdentityPostureReportResult!]!` | List previously run posture reports for a provider |
| `identityPostureTypes` | — | `[IdentityPostureReportDefinition!]!` | List all available identity posture report types |
| `lastRanReportTime` | `provider: ID` | `Time` | Timestamp of the last posture report run (`null` if none) |

### `identity-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `identity` | `id: ID!`, `provider: ID` | `Identity` | Look up a single identity by external ID and optional provider |
| `riskScoreHistory` | `input: RiskScoreHistoryQuery!` | `RiskScoreHistoryResponse!` | Daily risk score history for an entity over a time range |
| `identities` | `input: IdentitiesQuery! = {}` | `IdentitiesQueryResponse!` | Query identities in the current tenant |
| `identityFacets` | `query: IdentitiesQuery! = {}` | `IdentityFacetsResponse!` | Aggregated facet counts for identities |
| `identityDevice` | `id: ID!`, `provider: ID` | `IdentityDevice` | Look up a single identity device by external ID and optional provider |
| `identityDevices` | `input: IdentityDevicesQuery! = {}` | `IdentityDevicesQueryResponse!` | Query identity devices matching filters |
| `identityDeviceFacets` | `query: IdentityDevicesQuery! = {}` | `IdentityDeviceFacetsResponse!` | Aggregated facet counts for identity devices |
| `identityGroup` | `id: ID!`, `provider: ID` | `IdentityGroup` | Look up a single identity group by external ID and optional provider |
| `identityGroups` | `query: IdentityGroupsQuery! = {}` | `IdentityGroupsQueryResponse!` | Query identity groups matching filters |
| `identityGroupFacets` | `query: IdentityGroupsQuery! = {}` | `IdentityGroupFacetsResponse!` | Aggregated facet counts for identity groups |
| `identityProviders` | — | `[IdentityProvider!]!` | List all configured identity providers in the tenant |
| `primaryIdentityProvider` | — | `IdentityProvider` | Primary identity provider *(deprecated)* |
| `identityHierarchy` | `id: ID!`, `provider: ID`, `childLimit: Int! = 3`, `parentLimit: Int! = 5` | `IdentityHierarchy` | Direct reports, managers, and target identity hierarchy |
| `identityForLegacyEntities` | `entities: [String!]!`, `provider: ID` | `[Identity!]!` | Resolve legacy alert/detection entity strings to candidate identities |
| `identityForLegacyEntitiesLookup` | `entities: [String!]!`, `provider: ID` | `Map!` | Fast batch map from legacy entity strings to identity references |
| `identityGenericProfiles` | `id: ID!`, `provider: ID`, `startTime: Time`, `endTime: Time`, `feature: IdentityGenericProfileFeature!` | `IdentityGenericProfiles` | Recorded generic profiles for an identity over time |
| `identitiesOverview` | `input: IdentitiesOverviewQuery! = {}` | `IdentitiesOverview!` | Summary counts for identities, devices, groups, service principals, and domains |
| `identityServicePrincipal` | `id: ID!`, `provider: ID` | `IdentityServicePrincipal` | Look up a single service principal by ID and optional provider |
| `identityServicePrincipals` | `input: IdentityServicePrincipalsQuery! = {}` | `IdentityServicePrincipalsQueryResponse!` | Query identity service principals matching filters |
| `identityServicePrincipalFacets` | `input: IdentityServicePrincipalsQuery! = {}` | `IdentityServicePrincipalsFacetsResponse!` | Aggregated facet counts for service principals |
| `identitiesByOpenAlerts` | `provider: ID`, `limit: Int! = 10`, `earliest: Time`, `latest: Time` | `[IdentityOpenAlerts!]!` | Identities with the most open alerts *(deprecated — use Findings)* |
| `identitiesByAlerts` | `provider: ID`, `limit: Int! = 10`, `earliest: Time`, `latest: Time` | `[IdentityOpenAlerts!]!` | Identities with the most alerts *(deprecated)* |
| `identityProviderHealthStatuses` | — | `[IdentityProviderHealth!]!` | Health status for all identity providers in the tenant |
| `identitiesByReferences` | `references: [IdentityReferenceInput!]!` | `[Identity!]!` | Fetch identities matching any provided references |

### `live-endpoint-search-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `liveDiscoverQueries` | `params: LiveDiscoverQueryParams` | `LiveDiscoverQueryPage!` | List Live Discover queries |
| `liveDiscoverQuery` | `id: ID!` | `LiveDiscoverQueryResponse!` | Get a single Live Discover query |
| `liveDiscoverCategories` | — | `LiveDiscoverCategories!` | List query categories |
| `liveDiscoverQueryRuns` | `params: LiveDiscoverQueryRunParams` | `LiveDiscoverExecutionPage!` | List query runs |
| `liveDiscoverQueryRun` | `runId: ID!`, `params: LiveDiscoverQueryRunByIdParams` | `LiveDiscoverExecutionSummaryResponse!` | Get run summary/status |
| `liveDiscoverQueryRunEndpoints` | `runId: ID!`, `params: LiveDiscoverEndpointParams` | `LiveDiscoverEndpointExecutionPage!` | List per-endpoint run statuses |
| `liveDiscoverQueryRunResults` | `runId: ID!`, `params: LiveDiscoverQueryRunResultsParams` | `LiveDiscoverExecutionResultsPaged!` | Fetch paged run results |
| `liveDiscoverQueryRunResultsCsv` | `runId: ID!`, `params: liveDiscoverQueryRunResultsCsvRequestParams` | `liveDiscoverQueryRunResultsCsvResponse!` | Export run results as CSV |
| `liveDiscoverEndpointSearch` | `input: EndpointSessionsFilter!` | `LiveDiscoverEndpointsPaged!` | Search endpoints for Live Discover |

### `search-v1.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `search` | `urn: URN!` | `SearchV2!` | Retrieve search metadata and state |
| `searchResults` | `urn: URN!`, `cursor: String`, `limit: Int` | `SearchResultPage!` | Paginate completed search/partition results |

### `threat-timeline-v2.graphql`
| Query | Arguments | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `processLineageTreeSearch` | `input: LineageProcessInput!` | `LineageProcessResult` | Search process lineage tree |
| `lineageNodeTopRelatedEvents` | `input: LineageNodeTopRelatedEventsInput!` | `LineageNodeTopRelatedEventsResult` | Top related events for a lineage node |
| `searchLineage` | `input: SearchLineageInput!` | `[SearchLineageItem!]!` | Search lineage items (supports nested resolvers) |
| `enrichmentJobs` | `tokens: [UUID!]!` | `[EnrichmentJob!]!` | Check enrichment job statuses |
| `enrichmentQueries` | `queryIds: [UUID!]!` | `[EnrichmentQueryEntry!]!` | Retrieve enrichment query entries |

---

## 2. Mutations

### `ai-defense-activity-v1.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `updateSecureAITenantSettings` | `input: SecureAIUpdateTenantSettingsInput!` | `SecureAITenantSettings!` | Idempotent upsert of AI Defense tenant settings |

### `ai-defense-policy-v1.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `createPolicy` | `input: PolicyCreateInput!` | `Policy!` | Create an AI Defense policy |
| `updatePolicy` | `id: ID!`, `input: PolicyUpdateInput!` | `Policy!` | Update an AI Defense policy |
| `deletePolicy` | `id: ID!` | `Boolean!` | Delete an AI Defense policy |
| `movePolicy` | `id: ID!`, `afterId: ID` | `Policy!` | Move policy relative to anchor (`null` = top) |
| `reorderPolicies` | `policyIds: [ID!]!` | `[ID!]!` | Reorder policies explicitly |
| `enablePolicy` | `id: ID!` | `Policy!` | Enable an AI Defense policy |
| `disablePolicy` | `id: ID!` | `Policy!` | Disable an AI Defense policy |
| `clonePolicy` | `id: ID!` | `Policy!` | Deep-copy policy (created disabled) |

### `cases-v2.graphql`
| Mutation | Arguments | Return Type |
| :--- | :--- | :--- |
| `createCase` | `input: CreateCaseInput!` | `Case` |
| `updateCase` | `input: UpdateCaseInput!` | `Case` |
| `addEvidenceToCase` | `input: AddEvidenceToCaseInput!` | `AddEvidenceToCaseResult` |
| `removeEvidenceFromCase` | `input: RemoveEvidenceFromCaseInput!` | `RemoveEvidenceFromCaseResult` |
| `splitCase` | `input: SplitCaseInput!` | `SplitCaseResult!` |
| `mergeCase` | `input: MergeCaseInput!` | `MergeCaseResult!` |
| `createCaseRule` | `input: CreateCaseRuleInput!` | `CaseRule` |
| `updateCaseRule` | `input: UpdateCaseRuleInput!` | `CaseRule` |
| `deleteCaseRule` | `input: DeleteCaseRuleInput!` | `CaseRule` |
| `createCaseTemplate` | `input: CreateCaseTemplateInput!` | `CaseTemplate` |
| `updateCaseTemplate` | `input: UpdateCaseTemplateInput!` | `CaseTemplate` |
| `deleteCaseTemplate` | `input: DeleteCaseTemplateInput!` | `CaseTemplate` |
| `addCaseComment` | `input: AddCaseComment!` | `CaseComment` |
| `updateCaseComment` | `input: UpdateCaseCommentInput!` | `CaseComment` |
| `deleteCaseComment` | `input: DeleteCaseCommentInput!` | `CaseComment` |
| `startCaseFileUpload` | `input: StartCaseFileUploadInput!` | `CaseFileUpload` |
| `deleteCaseFile` | `input: DeleteCaseFileInput!` | `CaseFile` |
| `createCaseLink` | `input: CreateCaseLinkInput!` | `CaseLink` |
| `updateCaseLink` | `input: UpdateCaseLinkInput!` | `CaseLink` |
| `deleteCaseLink` | `input: DeleteCaseLinkInput!` | `CaseLink` |

### `detections-v2.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `alertsServiceUpdateInvestigationInfo` | `in: UpdateInvestigationRequestInput` | `UpdateInvestigationResponse` | Update investigation metadata |
| `alertsServiceUpdateResolutionInfo` | `in: UpdateResolutionRequestInput` | `UpdateResolutionResponse` | Update alert resolution status |
| `alertsServiceBulkInvestigationsProcessor` | `in: BulkInvestigationsRequestInput` | `BulkInvestigationsResponse` | Bulk add alerts to an investigation |
| `alertsServiceEvict` | `in: EvictRequestInput` | `EvictResponse` | `@deprecated` (no-op) |
| `alertsServiceUpdateThreatScore` | `in: UpdateThreatScoreRequestInput!` | `UpdateThreatScoreResponse` | Update threat score |
| `alertsServiceUpdateThreatScoreV2` | `in: UpdateThreatScoreV2RequestInput!` | `UpdateThreatScoreResponse` | Update threat score v2 |
| `detectionUpdateInvestigationInfo` | `in: UpdateInvestigationRequestInput` | `UpdateInvestigationResponse` | Detection investigation update |
| `detectionUpdateResolutionInfo` | `in: UpdateResolutionRequestInput` | `UpdateResolutionResponse` | Detection resolution update |
| `detectionBulkInvestigationsProcessor` | `in: BulkInvestigationsRequestInput` | `BulkInvestigationsResponse` | Bulk add detections to investigation |
| `detectionUpdateThreatScore` | `in: UpdateThreatScoreRequestInput!` | `UpdateThreatScoreResponse` | Update detection threat score |
| `detectionUpdateThreatScoreV2` | `in: UpdateThreatScoreV2RequestInput!` | `UpdateThreatScoreResponse` | Update detection threat score v2 |

### `identity-compromise-v1.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `setIdentityCompromiseMonitoredDomains` | `domains: [String!]!` | `Boolean!` | Replace monitored compromise domains (max 1000) |
| `submitIdentityCompromiseDomain` | `domain: String!` | `IdentityCompromiseDomain!` | Submit a new domain for compromise monitoring |
| `verifyIdentityCompromiseDomain` | `domain: String!` | `IdentityCompromiseDomain!` | Verify ownership of a submitted compromise domain |
| `removeIdentityCompromiseDomain` | `domain: String!` | `Boolean!` | Remove a domain from compromise monitoring |
| `upsertVIP` | `vip: VIPInput!` | `Boolean!` | Enable or update VIP credential-leak monitoring for an identity |
| `deleteVIP` | `externalId: String!` | `Boolean!` | Remove VIP monitoring status from an identity |

### `identity-findings-v1.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `setFindingStatus` | `id: ID!`, `status: FindingStatus!`, `reason: String` | `Finding` | Update status and optional reason for a finding |
| `ignoreCheck` | `id: ID!` | `Check` | Mark a posture security check as ignored for the tenant |
| `unignoreCheck` | `id: ID!` | `Check` | Re-enable an ignored posture security check |

### `identity-v1.graphql`
| Mutation | Arguments | Return Type | Notes |
| :--- | :--- | :--- | :--- |
| `setupIdentityProvider` | `type: IdentityProviderType!`, `credentials: Map!`, `options: IdentityProviderCreationOptions! = {}` | `SetupIdentityProviderResponse!` | Set up an identity provider *(deprecated — use `startIdentityProviderSetup`)* |
| `beginEntraTenantVerification` | `input: BeginEntraTenantVerificationInput!` | `EntraTenantVerificationChallenge!` | Start interactive Entra directory ownership verification |
| `startIdentityProviderSetup` | `type: IdentityProviderType!`, `options: StartIdentityProviderSetupOptions!` | `StartIdentityProviderSetupResponse!` | Automated setup of an identity provider *(deprecated — use `provisionIdentityProvider`)* |
| `provisionIdentityProvider` | `type: IdentityProviderType!`, `input: ProvisionIdentityProviderInput!` | `ProvisionIdentityProviderResponse!` | Provision an `ENTRA` or `ONPREM_AD` identity provider |
| `setupIdentityProviderResponseActions` | `provider: ID!` | `SetupIdentityProviderResponseActionsResponse!` | Set up orchestration playbooks/connections for response actions |
| `disableIdentityProviderResponseActions` | `provider: ID!` | `DisableIdentityProviderResponseActionsResponse!` | Disable response action playbooks for a provider |
| `setPrimaryIdentityProvider` | `id: ID!` | `Boolean!` | Set default primary provider *(deprecated)* |
| `renameIdentityProvider` | `id: ID!`, `name: String!` | `Boolean!` | Rename an existing identity provider |
| `disableIdentityProvider` | `id: ID!` | `Boolean!` | Disable an identity provider (stops ingestion/posture) |
| `enableIdentityProvider` | `id: ID!` | `Boolean!` | Re-enable a disabled identity provider |
| `deleteIdentityProvider` | `id: ID!` | `Boolean!` | Permanently delete a disabled identity provider and its identities |
| `generateIdentityCertificate` | `privateKeyID: ID`, `expiration: Time` | `IdentityCertificate!` | Generate a public/private certificate key pair (default 365 days) |
| `updateIdentityProviderCredentials` | `id: ID!`, `credentials: Map!` | `Boolean!` | Update credentials for an identity provider |
| `retryIdentityProviderProvisioning` | `id: ID!` | `RetryIdentityProviderProvisioningResponse!` | Retry failed top-level TRIP provisioning integrations |
| `setADProviderDomainDirectorySource` | `providerID: ID!`, `domain: String!`, `directorySourceID: String!` | `IdentityProvider!` | Link a DCS directory source to an on-prem AD domain |
| `setADProviderDomainDirectorySources` | `providerID: ID!`, `domains: [ADProviderDomainSelectionInput!]!` | `IdentityProvider!` | Replace all DCS directory source links on an on-prem AD provider |

### `live-endpoint-search-v1.graphql`
| Mutation | Arguments | Return Type |
| :--- | :--- | :--- |
| `createLiveDiscoverQuery` | `input: LiveDiscoverQueryInput!` | `LiveDiscoverQueryResponse!` |
| `updateLiveDiscoverQuery` | `id: ID!`, `input: LiveDiscoverUpdateQueryInput!` | `LiveDiscoverQueryResponse!` |
| `deleteLiveDiscoverQuery` | `id: ID!` | `DeletionResponse!` |
| `runLiveDiscoverQuery` | `input: LiveDiscoverExecutionRequest!` | `LiveDiscoverExecutionSummaryResponse!` |
| `cancelLiveDiscoverQueryRun` | `runId: ID!` | `LiveDiscoverExecutionSummaryResponse!` |
| `createLiveDiscoverSession` | — | `LiveDiscoverSessionResponse!` |
| `endpointSessions` | `input: EndpointSessionsInput!` | `EndpointSessionsResponse!` |
| `createLiveDiscoverCatalogCategory` | `input: LiveDiscoverCategoryInput!` | `LiveDiscoverCategoryResponse!` |
| `updateLiveDiscoverCatalogCategory` | `id: ID!`, `input: LiveDiscoverCategoryInput!` | `LiveDiscoverCategoryResponse!` |
| `deleteLiveDiscoverCatalogCategory` | `id: ID!` | `DeletionResponse!` |

### `search-v1.graphql`
| Mutation | Arguments | Return Type |
| :--- | :--- | :--- |
| `createSearch` | `input: CreateSearchInput` | `SearchV2!` |
| `getOrCreateSearch` | `input: CreateSearchInput` | `SearchV2!` |

### `threat-timeline-v2.graphql`
| Mutation | Arguments | Return Type |
| :--- | :--- | :--- |
| `enrichNode` | `input: EnrichNodeInput!` | `UUID!` |

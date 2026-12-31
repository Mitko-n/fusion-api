# REST API Endpoints Reference Catalog <a id="top"></a>

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Complete reference catalog of all 22 REST domain `StrEnum` classes, endpoint paths, HTTP methods, and query parameters in **`fusion-api`**.

> For GraphQL Queries and Mutations (`GraphQL.TAEGIS`), see the separate **[GraphQL API Reference Catalog](graphql_reference.md)**.

---

## Navigation Summary

| Domain Class | Description | Example Path |
| :--- | :--- | :--- |
| [**`AccountHealthCheck`**](#accounthealthcheck) | Account health checks, scores, snooze/unsnooze | `/account-health-check/v1/health-check` |
| [**`Accounts`**](#accounts) | Account access tokens (global host) | `/accounts/v1/access-tokens` |
| [**`Audit`**](#audit) | Audit event logs (global host) | `/audit/v1/audit-events` |
| [**`BusinessAutomation`**](#businessautomation) | Partner quotes, pricing, partner level (global host) | `/business-automation/v1/quotes` |
| [**`Cases`**](#cases) | Case management, detections, impacted entities, MITRE *(Legacy — prefer GraphQL)* | `/cases/v1/cases` |
| [**`CloudSecurity`**](#cloudsecurity) | Cloud Security runtime detection profiles | `/cloud-security/v1/profiles` |
| [**`Common`**](#common) | Alerts, directory users/groups, admin roles | `/common/v1/alerts` |
| [**`Detections`**](#detections) | Security detections telemetry *(Legacy — prefer GraphQL)* | `/detections/v1/detections` |
| [**`DnsProtection`**](#dnsprotection) | DNS protection locations, policies, internal domains | `/dns-protection/v2/locations` |
| [**`Email`**](#email) | Mailboxes, quarantine, policy rules, S/MIME | `/email/v1/mailboxes` |
| [**`Endpoint`**](#endpoint) | Endpoints, isolation, scans, tamper protection, policies, groups | `/endpoint/v1/endpoints` |
| [**`Firewall`**](#firewall) | Managed firewalls, groups, backups, firmware upgrades | `/firewall/v1/firewalls` |
| [**`Licensing`**](#licensing) | Account and firewall licensing (global host) | `/licenses/v1/licenses` |
| [**`LiveDiscover`**](#livediscover) | Live Discover categories, queries, runs, results *(Legacy — prefer GraphQL)* | `/live-discover/v1/queries` |
| [**`Mobile`**](#mobile) | Mobile OS, devices, properties, actions, app groups, policies | `/mobile/v1/devices` |
| [**`Siem`**](#siem) | SIEM integration events and alerts feeds | `/siem/v1/events` |
| [**`Switch`**](#switch) | Sophos Switch MAC filtering and tasks | `/switch/v1/tasks` |
| [**`Tenancy`**](#tenancy) | Partner & Organization multi-tenant management (global host) | `/tenants` |
| [**`UserActivityVerification`**](#useractivityverification) | User activity verification attestations | `/user-activity-verification/v1/attestations` |
| [**`WebFiltering`**](#webfiltering) | Web filtering profiles and site lists | `/web-filters/v1/profiles` |
| [**`WiFi`**](#wifi) | Sophos Wireless MAC filtering and tasks | `/wifi/v1/tasks` |
| [**`XdrQuery`**](#xdrquery) | XDR Data Lake query categories, runs, and results *(Legacy — prefer GraphQL)* | `/xdr-query/v1/queries/runs` |

---

## HTTP Method Usage

All REST endpoints work directly with the client HTTP verb methods (`get`, `post`, `patch`, `put`, `delete`):

```python
# 1. GET collection (auto-paginated by default)
endpoints = client.get(Endpoint.ENDPOINTS, params={"pageSize": 100, "fields": "id,hostname"})

# 2. GET single resource (substitutes {id} or appends identifier)
endpoint = client.get(Endpoint.ENDPOINTS, id="00000000-0000-0000-0000-000000000101")

# 3. Multi-placeholder resource (Mapping or Sequence)
client.delete(Common.USER_GROUP_MEMBERSHIP, id={"userId": "u-1", "groupId": "g-1"})

# 4. POST resource or action (opt-in pagination for search endpoints via auto_paginate=True)
alerts = client.post(Common.ALERTS_SEARCH, data={"severity": ["high"]}, auto_paginate=True)

# 5. PATCH / PUT resource
client.patch(Endpoint.ISOLATION, id="00000000-0000-0000-0000-000000000101", data={"enabled": True})

# 6. DELETE resource
client.delete(WebFiltering.SITE_LIST_DETAIL, id="site-list-id-123")
```

---

## Common Query Parameters Across Endpoints

Most Sophos Fusion REST collection endpoints accept standardized pagination, projection, sorting, and search query parameters:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `page` | `int` | 1-based page number for numbered pagination (disables auto-pagination when passed explicitly). |
| `pageSize` | `int` | Maximum items returned per page. |
| `pageTotal` | `bool` | Request `pages.total` / `pages.items` totals in numbered pagination responses. |
| `pageFromKey` | `str` | Cursor token from `pages.nextKey` for keyset/cursor pagination (disables auto-pagination when passed explicitly). |
| `fields` | `str` / `list[str]` | Comma-separated or repeated field names to return (e.g., `"id,name,apiHost"`). |
| `view` | `str` | Response detail level supported on Endpoint and Mobile APIs (e.g., `basic`, `summary`, `full`). |
| `sort` | `str` / `list[str]` | Sort order (e.g., `hostname:asc`, `raisedAt:desc`). |
| `search` | `str` | Free-text search filter. |
| `searchFields` | `str` / `list[str]` | Fields to restrict `search` matching against. |
| `ids` | `str` / `list[str]` | Filter results to specific resource IDs. |

---

## Domain Endpoint Catalogs

### `AccountHealthCheck` <a id="accounthealthcheck"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `HEALTH_CHECK` | `/account-health-check/v1/health-check` | `GET` | `checks`, `products` |
| `SNOOZE` | `/account-health-check/v1/snooze` | `POST` | — |
| `UNSNOOZE` | `/account-health-check/v1/unsnooze` | `POST` | — |
| `SCORES_HISTORICAL` | `/account-health-check/v1/scores/historical` | `GET` | `startDate`, `endDate` |
| `SCORES_REGIONAL` | `/account-health-check/v1/scores/regional` | `GET` | — |

---

### `Accounts` <a id="accounts"></a>
Global host endpoints (`/accounts/*`).

| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `ACCESS_TOKENS` | `/accounts/v1/access-tokens` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `ACCESS_TOKEN_DETAIL` | `/accounts/v1/access-tokens/{tokenId}` | `PATCH`, `DELETE` | — |

---

### `Audit` <a id="audit"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `AUDIT_EVENTS` | `/audit/v1/audit-events` | `GET` | `startDate`, `endDate`, `originIpAddress`, `modifiedBy`, `modifierAccountId`, `resourceOwnerId`, `pageFromKey`, `pageSize`, `fields` |
| `LOGS` | `/audit/v1/audit-events` | `GET` | Alias for `AUDIT_EVENTS` |

---

### `BusinessAutomation` <a id="businessautomation"></a>
Global host endpoints (`/business-automation/*`).

| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `QUOTES` | `/business-automation/v1/quotes` | `GET` | `type`, `billingCategoryType`, `autogenerated`, `createdByPartner`, `amendAndExtend`, `includeNFRQuotes`, `createdMinutesAgo`, `approvedMinutesAgo`, `approvedFrom`, `approvedTo`, `expiresWithinDays`, `page`, `pageSize` |
| `QUOTE_DETAIL` | `/business-automation/v1/quotes/{proposalNumber}` | `GET` | — |
| `PARTNERS_LEVEL` | `/business-automation/v1/partners/level` | `GET` | `billingSubRegion`, `name`, `updatedDate`, `ediNumber`, `page`, `pageSize` |
| `PRICING` | `/business-automation/v1/pricing` | `POST` | — |

---

### `Cases` <a id="cases"></a>
> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`cases-v2.graphql`) for case management. See the [Cases GraphQL Guide](graphql/cases_graphql_guide.md) and [GraphQL API Reference](graphql_reference.md).

| Member | Path | Typical Methods |
| :--- | :--- | :--- |
| `CASES` | `/cases/v1/cases` | `GET`, `POST` |
| `CASE_DETAIL` | `/cases/v1/cases/{id}` | `GET`, `PATCH`, `DELETE` |
| `CASE_DETECTIONS` | `/cases/v1/cases/{id}/detections` | `GET`, `POST` |
| `CASE_IMPACTED_ENTITIES` | `/cases/v1/cases/{id}/impacted-entities` | `GET` |
| `CASE_MITRE_SUMMARY` | `/cases/v1/cases/{id}/mitre-attack-summary` | `GET` |

---

### `CloudSecurity` <a id="cloudsecurity"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `PROFILES` | `/cloud-security/v1/profiles` | `GET`, `POST`, `DELETE` | `page`, `pageSize`, `searchTerm`, `profileIds` |
| `PROFILE_DETAIL` | `/cloud-security/v1/profiles/{profileId}` | `GET`, `PUT` | `version`, `name` |
| `PROFILE_DEFAULT_CONTENTS` | `/cloud-security/v1/profiles/default-contents` | `GET` | — |

---

### `Common` <a id="common"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `ALERTS` | `/common/v1/alerts` | `GET` | `groupKey`, `from`, `to`, `sort`, `product`, `category`, `severity`, `ids`, `fields`, `pageSize`, `pageFromKey`, `pageTotal` |
| `ALERTS_SEARCH` | `/common/v1/alerts/search` | `POST` | `groupKey`, `from`, `to`, `sort`, `product`, `category`, `severity`, `ids`, `fields`, `pageSize`, `pageFromKey`, `pageTotal` |
| `ALERT_DETAIL` | `/common/v1/alerts/{id}` | `GET` | — |
| `ALERT_ACTIONS` | `/common/v1/alerts/{id}/actions` | `POST` | — |
| `ADMINS` | `/common/v1/admins` | `GET`, `POST` | `sort`, `fields`, `search`, `searchFields`, `roleId`, `page`, `pageTotal`, `pageSize` |
| `ADMIN_DETAIL` | `/common/v1/admins/{adminId}` | `GET`, `DELETE` | `fields` |
| `ADMIN_ROLE_ASSIGNMENTS` | `/common/v1/admins/{adminId}/role-assignments` | `GET`, `POST` | — |
| `ADMIN_ROLE_ASSIGNMENT_DETAIL` | `/common/v1/admins/{adminId}/role-assignments/{assignmentId}` | `GET`, `DELETE` | — |
| `USERS` | `/common/v1/directory/users` | `GET`, `POST` | `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `ids`, `search`, `searchFields`, `sourceType`, `groupId`, `domain` |
| `USER_DETAIL` | `/common/v1/directory/users/{id}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `USER_GROUPS_MEMBERSHIPS` | `/common/v1/directory/users/{userId}/groups` | `GET`, `POST`, `DELETE` | `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `search`, `searchFields`, `sourceType`, `domain`, `ids` |
| `USER_GROUP_MEMBERSHIP` | `/common/v1/directory/users/{userId}/groups/{groupId}` | `DELETE` | — |
| `USER_GROUPS` | `/common/v1/directory/user-groups` | `GET`, `POST` | `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `ids`, `search`, `searchFields`, `sourceType`, `userId`, `parentGroupId`, `domain` |
| `USER_GROUP_DETAIL` | `/common/v1/directory/user-groups/{groupId}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `USER_GROUP_USERS` | `/common/v1/directory/user-groups/{groupId}/users` | `GET`, `POST`, `DELETE` | `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `search`, `searchFields`, `sourceType`, `domain`, `ids` |
| `USER_GROUP_USER_DETAIL` | `/common/v1/directory/user-groups/{groupId}/users/{userId}` | `DELETE` | — |
| `ADMIN_ROLES` | `/common/v1/directory/admin-roles` | `GET` | — |
| `ROLES` | `/common/v1/roles` | `GET`, `POST` | `type`, `principalType`, `fields` |
| `ROLE_DETAIL` | `/common/v1/roles/{roleId}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `ROLE_PERMISSION_SETS` | `/common/v1/roles/permission-sets` | `GET` | `fields`, `type`, `product`, `access`, `allowedInCustomRole`, `principalType` |

---

### `Detections` <a id="detections"></a>
> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`detections-v2.graphql`) for detections and alerts queries/mutations. See the [Detections GraphQL Guide](graphql/detections_graphql_guide.md) and [GraphQL API Reference](graphql_reference.md).

| Member | Path | Typical Methods |
| :--- | :--- | :--- |
| `DETECTIONS` | `/detections/v1/detections` | `GET` |
| `DETECTION_DETAIL` | `/detections/v1/detections/{id}` | `GET` |

---

### `DnsProtection` <a id="dnsprotection"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `LOCATIONS` | `/dns-protection/v2/locations` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `name`, `nameContains`, `type`, `isDefault`, `ipAddressesContains`, `domainNames`, `includeDeleted`, `sort` |
| `LOCATION_DETAIL` | `/dns-protection/v2/locations/{id}` | `GET`, `PATCH`, `DELETE` | — |
| `POLICIES` | `/dns-protection/v2/policies` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `name`, `nameContains`, `categoryPolicy`, `safeSearchYouTubeRestrictionLevel`, `safeSearchForSearchEnginesEnabled`, `safeSearchForYouTubeEnabled`, `sort` |
| `POLICY_DETAIL` | `/dns-protection/v2/policies/{id}` | `GET`, `PATCH`, `DELETE` | — |
| `INTERNAL_DOMAINS` | `/dns-protection/v2/internal-domains` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `name`, `nameContains`, `domainNames`, `sort` |
| `CUSTOM_DOMAINS` | `/dns-protection/v2/custom-domains` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `name`, `nameContains`, `domainNames`, `sort` |
| `CUSTOM_DOMAIN_DETAIL` | `/dns-protection/v2/custom-domains/{id}` | `GET`, `PATCH`, `DELETE` | — |

---

### `Email` <a id="email"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `MAILBOXES` | `/email/v1/mailboxes` | `GET`, `POST` | `pageFromKey`, `pageSize`, `name`, `nameStartsWith`, `email`, `emailStartsWith`, `createdAfter`, `createdBefore`, `type`, `bulkSenderPrivilegeStatus`, `blocked`, `distributionListOwnedBy`, `alias`, `aliasesStartWith`, `delegate` |
| `MAILBOX_DETAIL` | `/email/v1/mailboxes/{id}` | `GET`, `PATCH`, `DELETE` | — |
| `MAILBOXES_BULK` | `/email/v1/mailboxes/bulk` | `POST` | — |
| `MAILBOXES_DELETE` | `/email/v1/mailboxes/delete` | `POST` | — |
| `MAILBOX_ALIASES` | `/email/v1/mailboxes/{id}/aliases` | `POST` | — |
| `MAILBOX_DELEGATES` | `/email/v1/mailboxes/{id}/delegates` | `POST` | — |
| `MAILBOX_DISTRIBUTION_LIST_OWNERS` | `/email/v1/mailboxes/{id}/distribution-list-owners` | `POST` | — |
| `MAILBOX_BULKSENDER_PRIVILEGE_REQUEST` | `/email/v1/mailboxes/{id}/bulksender-privilege-request` | `POST` | — |
| `MESSAGE_CLAWBACK` | `/email/v1/messages/{id}/clawback` | `POST` | — |
| `MESSAGE_STATUS` | `/email/v1/messages/{id}/status` | `GET` | — |
| `POLICY_RULES` | `/email/v1/policies/rules` | `GET`, `POST` | — |
| `QUARANTINE_SEARCH` | `/email/v1/quarantine/messages/search` | `POST` | — |
| `QUARANTINE_DELETE` | `/email/v1/quarantine/messages/delete` | `POST` | — |
| `QUARANTINE_RELEASE` | `/email/v1/quarantine/messages/release` | `POST` | — |
| `QUARANTINE_MESSAGE_PREVIEW` | `/email/v1/quarantine/messages/{id}/preview` | `GET` | — |
| `QUARANTINE_MESSAGE_URLS` | `/email/v1/quarantine/messages/{id}/urls` | `GET` | `pageSize`, `page` |
| `QUARANTINE_MESSAGE_ATTACHMENTS` | `/email/v1/quarantine/messages/{id}/attachments` | `GET` | `pageSize`, `page` |
| `QUARANTINE_MESSAGE_ATTACHMENTS_STRIP` | `/email/v1/quarantine/messages/{id}/attachments/strip` | `POST` | — |
| `QUARANTINE_MESSAGE_ATTACHMENTS_REATTACH` | `/email/v1/quarantine/messages/{id}/attachments/reattach` | `POST` | — |
| `QUARANTINE_MESSAGE_ATTACHMENTS_DOWNLOAD` | `/email/v1/quarantine/messages/{id}/attachments/download` | `POST` | — |
| `QUARANTINE_DOWNLOAD_STATUS` | `/email/v1/quarantine/downloads/{downloadId}/status` | `GET` | — |
| `POST_DELIVERY_QUARANTINE_SEARCH` | `/email/v1/post-delivery-quarantine/messages/search` | `POST` | — |
| `POST_DELIVERY_QUARANTINE_RELEASE` | `/email/v1/post-delivery-quarantine/messages/release` | `POST` | — |
| `POST_DELIVERY_QUARANTINE_DELETE` | `/email/v1/post-delivery-quarantine/messages/delete` | `POST` | — |
| `POST_DELIVERY_QUARANTINE_MESSAGE_PREVIEW` | `/email/v1/post-delivery-quarantine/messages/{id}/preview` | `GET` | — |
| `POST_DELIVERY_QUARANTINE_MESSAGE_ATTACHMENTS` | `/email/v1/post-delivery-quarantine/messages/{id}/attachments` | `GET` | `pageSize`, `page` |
| `POST_DELIVERY_QUARANTINE_MESSAGE_ATTACHMENTS_DOWNLOAD` | `/email/v1/post-delivery-quarantine/messages/{id}/attachments/download` | `POST` | — |
| `POST_DELIVERY_QUARANTINE_DOWNLOAD_STATUS` | `/email/v1/post-delivery-quarantine/downloads/{downloadId}/status` | `GET` | — |
| `SMIME_CONFIG` | `/email/v1/smime/config` | `GET`, `POST`, `PATCH` | — |
| `SMIME_CONFIG_DELETE` | `/email/v1/smime/config/{deleteToken}` | `DELETE` | — |
| `SMIME_USERS_INTERNAL` | `/email/v1/smime/users/internal` | `GET`, `POST`, `DELETE` | `userName`, `email`, `emailStartsWith`, `certValidBefore`, `certValidAfter`, `certExpiryBefore`, `certExpiryAfter`, `certFingerprint`, `issuerCN`, `pageFromKey`, `pageSize` |
| `SMIME_USERS_INTERNAL_CERT` | `/email/v1/smime/users/internal/certificate` | `POST` | — |
| `SMIME_USERS_INTERNAL_CERT_DETAIL` | `/email/v1/smime/users/internal/certificate/{fingerprint}` | `GET` | — |
| `SMIME_USERS_EXTERNAL` | `/email/v1/smime/users/external` | `GET`, `DELETE` | `email`, `emailStartsWith`, `certValidBefore`, `certValidAfter`, `certExpiryBefore`, `certExpiryAfter`, `certFingerprint`, `issuerCN`, `pageFromKey`, `pageSize` |
| `SMIME_USERS_EXTERNAL_CERT` | `/email/v1/smime/users/external/certificate` | `POST` | — |
| `SMIME_USERS_EXTERNAL_CERT_DETAIL` | `/email/v1/smime/users/external/certificate/{fingerprint}` | `GET` | — |
| `SMIME_INTERNAL_CA` | `/email/v1/smime/ca/internal` | `GET`, `POST` | — |
| `SMIME_INTERNAL_CA_CERT` | `/email/v1/smime/ca/internal/certificate` | `GET`, `POST` | — |
| `SMIME_EXTERNAL_CAS` | `/email/v1/smime/cas/external` | `GET`, `DELETE` | `commonName`, `certValidBefore`, `certValidAfter`, `certExpiryBefore`, `certExpiryAfter`, `certFingerprint`, `issuerCN`, `pageFromKey`, `pageSize` |
| `SMIME_EXTERNAL_CA_CERT` | `/email/v1/smime/cas/external/certificate` | `POST` | — |
| `SMIME_EXTERNAL_CA_CERT_DETAIL` | `/email/v1/smime/cas/external/certificate/{fingerprint}` | `GET` | — |

---

### `Endpoint` <a id="endpoint"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `ENDPOINTS` | `/endpoint/v1/endpoints` | `GET` | `pageFromKey`, `pageSize`, `pageTotal`, `sort`, `healthStatus`, `type`, `tamperProtectionEnabled`, `tamperProtectionSupported`, `lockdownStatus`, `overallEncryptionStatus`, `lastSeenBefore`, `lastSeenAfter`, `lastOsUpdateBefore`, `lastOsUpdateAfter`, `ids`, `isolationStatus`, `hostnameContains`, `serialNumberContains`, `associatedPersonContains`, `groupNameContains`, `search`, `searchFields`, `ipAddresses`, `online`, `cloud`, `fields`, `view`, `assignedToGroup`, `groupIds`, `macAddresses`, `includeTags`, `excludeTags`, `hasTags`, `lastAgentUpdateBefore`, `lastAgentUpdateAfter` |
| `ENDPOINT_DETAIL` | `/endpoint/v1/endpoints/{endpointId}` | `GET`, `DELETE` | `fields`, `view` |
| `ENDPOINTS_DELETE` | `/endpoint/v1/endpoints/delete` | `POST` | — |
| `ENDPOINTS_RESTORE` | `/endpoint/v1/endpoints/restore` | `POST` | — |
| `ENDPOINT_RESTORE` | `/endpoint/v1/endpoints/{endpointId}/restore` | `POST` | — |
| `ADAPTIVE_ATTACK_PROTECTION` | `/endpoint/v1/endpoints/{endpointId}/adaptive-attack-protection` | `GET`, `POST` | — |
| `FORENSIC_LOGS` | `/endpoint/v1/endpoints/{endpointId}/forensic-logs` | `POST` | — |
| `FORENSIC_LOG_DETAIL` | `/endpoint/v1/endpoints/{endpointId}/forensic-logs/{forensicLogRequestId}` | `GET` | — |
| `MEMORY_DUMPS` | `/endpoint/v1/endpoints/{endpointId}/memory-dumps` | `POST` | — |
| `MEMORY_DUMP_DETAIL` | `/endpoint/v1/endpoints/{endpointId}/memory-dumps/{memoryDumpRequestId}` | `GET` | — |
| `MAINTENANCE_MODE` | `/endpoint/v1/endpoints/{endpointId}/maintenance-mode` | `POST` | — |
| `ISOLATION` | `/endpoint/v1/endpoints/{id}/isolation` | `GET`, `PATCH` | — |
| `BULK_ISOLATION` | `/endpoint/v1/endpoints/isolation` | `POST` | — |
| `SCANS` | `/endpoint/v1/endpoints/{id}/scans` | `POST` | — |
| `BULK_SCANS` | `/endpoint/v1/endpoints/scans` | `POST` | — |
| `TAMPER_PROTECTION` | `/endpoint/v1/endpoints/{id}/tamper-protection` | `GET`, `POST` | — |
| `BULK_TAMPER_PROTECTION` | `/endpoint/v1/endpoints/tamper-protection` | `POST` | — |
| `RESET_HEALTH` | `/endpoint/v1/endpoints/reset-health` | `POST` | — |
| `SETTINGS` | `/endpoint/v1/settings` | `GET`, `PATCH` | — |
| `SETTINGS_ALLOWED_ITEMS` | `/endpoint/v1/settings/allowed-items` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_ALLOWED_ITEM_DETAIL` | `/endpoint/v1/settings/allowed-items/{allowedItemId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_BLOCKED_ITEMS` | `/endpoint/v1/settings/blocked-items` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_BLOCKED_ITEM_DETAIL` | `/endpoint/v1/settings/blocked-items/{blockedItemId}` | `GET`, `DELETE` | — |
| `SETTINGS_DEVICE_SOFTWARE` | `/endpoint/v1/settings/device-software` | `PATCH` | — |
| `SETTINGS_WEB_CONTROL_LOCAL_SITES` | `/endpoint/v1/settings/web-control/local-sites` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_WEB_CONTROL_LOCAL_SITE_DETAIL` | `/endpoint/v1/settings/web-control/local-sites/{localSiteId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_WEB_CONTROL_CATEGORIES` | `/endpoint/v1/settings/web-control/categories` | `GET` | — |
| `SETTINGS_WEB_CONTROL_TLS_DECRYPTION` | `/endpoint/v1/settings/web-control/tls-decryption` | `GET`, `PATCH` | — |
| `SETTINGS_WEB_CONTROL_TLS_EXCLUDED_WEBSITES` | `/endpoint/v1/settings/web-control/tls-decryption/excluded-websites` | `GET`, `PATCH`, `DELETE` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_TAMPER_PROTECTION` | `/endpoint/v1/settings/tamper-protection` | `GET` | — |
| `SETTINGS_EXCLUSIONS_SCANNING` | `/endpoint/v1/settings/exclusions/scanning` | `GET`, `POST` | `type`, `page`, `pageSize`, `pageTotal` |
| `SETTINGS_EXCLUSION_SCANNING_DETAIL` | `/endpoint/v1/settings/exclusions/scanning/{exclusionId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_EXPLOIT_MITIGATION_DETECTED` | `/endpoint/v1/settings/exploit-mitigation/detected-exploits` | `GET` | `page`, `pageSize`, `pageTotal`, `thumbprintNotIn` |
| `SETTINGS_EXPLOIT_MITIGATION_DETECTED_DETAIL` | `/endpoint/v1/settings/exploit-mitigation/detected-exploits/{detectedExploitId}` | `GET` | — |
| `SETTINGS_EXPLOIT_MITIGATION_CATEGORIES` | `/endpoint/v1/settings/exploit-mitigation/categories` | `GET` | — |
| `SETTINGS_EXPLOIT_MITIGATION_APPLICATIONS` | `/endpoint/v1/settings/exploit-mitigation/applications` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `type`, `modified` |
| `SETTINGS_EXPLOIT_MITIGATION_APPLICATION_DETAIL` | `/endpoint/v1/settings/exploit-mitigation/applications/{exploitMitigationApplicationId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_EXCLUSIONS_IPS` | `/endpoint/v1/settings/exclusions/intrusion-prevention` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_EXCLUSION_IPS_DETAIL` | `/endpoint/v1/settings/exclusions/intrusion-prevention/{exclusionId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_EXCLUSIONS_ISOLATION` | `/endpoint/v1/settings/exclusions/isolation` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SETTINGS_EXCLUSION_ISOLATION_DETAIL` | `/endpoint/v1/settings/exclusions/isolation/{exclusionId}` | `GET`, `PATCH`, `DELETE` | — |
| `SETTINGS_PERIPHERAL_CONTROL_PERIPHERALS` | `/endpoint/v1/settings/peripheral-control/peripherals` | `GET` | `page`, `pageSize`, `pageTotal`, `lastSeenAfter`, `lastSeenBefore`, `type` |
| `SETTINGS_PERIPHERAL_CONTROL_PERIPHERAL_DETAIL` | `/endpoint/v1/settings/peripheral-control/peripherals/{peripheralId}` | `GET` | — |
| `SETTINGS_MIGRATION` | `/endpoint/v1/settings/migration` | `GET` | — |
| `SETTINGS_EVENT_JOURNAL` | `/endpoint/v1/settings/event-journal/{endpointType}` | `GET`, `PATCH` | — |
| `BLOCKED_ADDRESSES` | `/endpoint/v1/settings/blocked-addresses` | `GET` | `page`, `pageSize`, `pageTotal`, `sort` |
| `BLOCKED_ADDRESSES_BULK` | `/endpoint/v1/settings/blocked-addresses/bulk` | `POST` | — |
| `BLOCKED_ADDRESSES_DELETE` | `/endpoint/v1/settings/blocked-addresses/bulk/delete` | `POST` | — |
| `POLICY_SUMMARY` | `/endpoint/v1/endpoints/{id}/policy-summary` | `GET` | — |
| `POLICIES` | `/endpoint/v1/policies` | `GET`, `POST` | `policyType`, `page`, `pageSize`, `pageTotal`, `fields` |
| `POLICIES_SETTINGS` | `/endpoint/v1/policies/settings` | `GET` | `policyType` |
| `POLICY_DETAIL` | `/endpoint/v1/policies/{id}` | `GET`, `PATCH`, `DELETE` | — |
| `POLICY_SETTINGS` | `/endpoint/v1/policies/{policyId}/settings` | `GET`, `PATCH` | — |
| `POLICY_SETTINGS_RESET` | `/endpoint/v1/policies/{policyId}/settings/reset` | `POST` | — |
| `POLICY_SETTING_DETAIL` | `/endpoint/v1/policies/{policyId}/settings/{settingKey}` | `GET` | — |
| `POLICY_SETTING_RESET` | `/endpoint/v1/policies/{policyId}/settings/{settingKey}/reset` | `POST` | — |
| `POLICY_CLONE` | `/endpoint/v1/policies/{policyId}/clone` | `POST` | — |
| `POLICY_BASE` | `/endpoint/v1/policies/{policyType}/base` | `GET`, `PATCH` | — |
| `POLICY_BASE_SETTINGS` | `/endpoint/v1/policies/{policyType}/base/settings` | `GET`, `PATCH` | — |
| `POLICY_BASE_SETTINGS_RESET` | `/endpoint/v1/policies/{policyType}/base/settings/reset` | `POST` | — |
| `POLICY_BASE_SETTING_DETAIL` | `/endpoint/v1/policies/{policyType}/base/settings/{settingKey}` | `GET`, `PATCH` | — |
| `POLICY_BASE_SETTING_RESET` | `/endpoint/v1/policies/{policyType}/base/settings/{settingKey}/reset` | `POST` | — |
| `POLICY_BASE_CLONE` | `/endpoint/v1/policies/{policyType}/base/clone` | `POST` | — |
| `GROUPS` | `/endpoint/v1/endpoint-groups` | `GET`, `POST` | `groupType`, `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `ids`, `search`, `searchFields`, `endpointIds` |
| `GROUP_TYPES` | `/endpoint/v1/endpoint-groups/types/{groupType}` | `GET` | `sort`, `fields`, `page`, `pageTotal`, `pageSize`, `ids`, `search`, `searchFields`, `endpointIds` |
| `GROUP_DETAIL` | `/endpoint/v1/endpoint-groups/{id}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `GROUP_ENDPOINTS` | `/endpoint/v1/endpoint-groups/{groupId}/endpoints` | `GET`, `POST`, `DELETE` | `sort`, `fields`, `pageFromKey`, `pageTotal`, `pageSize`, `search`, `searchFields`, `ids` |
| `GROUP_ENDPOINT_DETAIL` | `/endpoint/v1/endpoint-groups/{groupId}/endpoints/{endpointId}` | `DELETE` | — |
| `GROUP_ENDPOINTS_BULK` | `/endpoint/v1/endpoint-groups/endpoints` | `POST` | — |
| `MIGRATIONS` | `/endpoint/v1/migrations` | `GET`, `POST` | `mode`, `page`, `pageSize`, `pageTotal` |
| `MIGRATION_DETAIL` | `/endpoint/v1/migrations/{migrationJobId}` | `GET`, `PUT` | — |
| `MIGRATION_ENDPOINTS` | `/endpoint/v1/migrations/{migrationJobId}/endpoints` | `GET` | `page`, `pageSize`, `pageTotal` |
| `SOFTWARE_PACKAGES_RECOMMENDED` | `/endpoint/v1/software/packages/recommended` | `GET` | — |
| `SOFTWARE_PACKAGES_STATIC` | `/endpoint/v1/software/packages/static` | `GET` | `sort`, `endpointType`, `platform`, `type`, `expiresFrom`, `expiresTo`, `releasedFrom`, `releasedTo` |
| `SOFTWARE_PACKAGE_STATIC_DETAIL` | `/endpoint/v1/software/packages/static/{staticPackageId}` | `GET` | — |
| `SOFTWARE_PACKAGE_STATIC_ADD` | `/endpoint/v1/software/packages/static/{staticPackageId}/add` | `POST` | — |
| `SOFTWARE_COMMENTS` | `/endpoint/v1/software/comments` | `GET` | — |
| `SOFTWARE_COMMENT_DETAIL` | `/endpoint/v1/software/comments/{staticPackageId}` | `GET`, `PUT`, `DELETE` | — |
| `DOWNLOADS` | `/endpoint/v1/downloads` | `GET` | `requestedProducts`, `platforms` |
| `DOWNLOADS_HELM_VALUES` | `/endpoint/v1/downloads/helm/values` | `GET` | — |
| `UPDATE_CHECKS` | `/endpoint/v1/endpoints/{id}/update-checks` | `POST` | — |
| `TAGS_ASSIGNMENT` | `/endpoint/v1/tags/assignment` | `POST` | — |

---

### `Firewall` <a id="firewall"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `FIREWALLS` | `/firewall/v1/firewalls` | `GET` | `page`, `pageTotal`, `pageSize`, `groupId`, `search` |
| `FIREWALL_DETAIL` | `/firewall/v1/firewalls/{firewallId}` | `PATCH`, `DELETE` | — |
| `FIREWALL_ACTION` | `/firewall/v1/firewalls/{firewallId}/action` | `POST` | — |
| `FIRMWARE_UPGRADE_CHECK` | `/firewall/v1/firewalls/actions/firmware-upgrade-check` | `POST` | — |
| `FIRMWARE_UPGRADE` | `/firewall/v1/firewalls/actions/firmware-upgrade` | `POST`, `DELETE` | `ids` |
| `GROUPS` | `/firewall/v1/firewall-groups` | `GET`, `POST` | `page`, `pageTotal`, `pageSize`, `recurseSubgroups`, `search`, `searchFields` |
| `GROUP_DETAIL` | `/firewall/v1/firewall-groups/{id}` | `PATCH`, `DELETE` | — |
| `GROUP_SYNC_STATUS` | `/firewall/v1/firewall-groups/{groupId}/firewalls/sync-status` | `GET` | `ids`, `page`, `pageTotal`, `pageSize` |
| `BACKUPS` | `/firewall/v1/firewalls/{id}/backups` | `GET`, `POST` | — |
| `UPGRADES` | `/firewall/v1/firewalls/{id}/upgrades` | `POST` | — |
| `FIRMWARE_VERSIONS` | `/firewall/v1/firmware-versions` | `GET` | — |
| `CONFIG_EXPORT` | `/firewall/v1/firewall-config/firewalls/{firewallId}/export` | `POST` | — |
| `CONFIG_IMPORT` | `/firewall/v1/firewall-config/firewalls/import` | `POST` | — |
| `CONFIG_IMPORT_UPLOAD_COMPLETE` | `/firewall/v1/firewall-config/firewalls/import/{transactionId}/upload-complete` | `POST` | — |
| `CONFIG_TRANSACTION` | `/firewall/v1/firewall-config/firewalls/transactions/{transactionId}` | `GET` | — |
| `FIREWALL_TRANSACTION` | `/firewall/v1/firewall-config/firewalls/{firewallId}/transactions/{transactionId}` | `GET` | `fields` |
| `MDR_THREAT_FEED` | `/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed` | `GET` | — |
| `MDR_THREAT_FEED_SETTINGS` | `/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/settings` | `PATCH` | — |
| `MDR_THREAT_FEED_INDICATORS` | `/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators` | `POST`, `DELETE` | — |
| `MDR_THREAT_FEED_INDICATORS_DELETE` | `/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators/delete` | `POST` | — |
| `MDR_THREAT_FEED_INDICATORS_SEARCH` | `/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators/search` | `POST` | — |

---

### `Licensing` <a id="licensing"></a>
Global host endpoints (`/licenses/*`).

| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `LICENSES` | `/licenses/v1/licenses` | `GET` | — |
| `FIREWALLS` | `/licenses/v1/licenses/firewalls` | `GET` | `page`, `pageSize`, `pageTotal`, `sort` |

---

### `LiveDiscover` <a id="livediscover"></a>
> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`live-endpoint-search-v1.graphql`) for Live Discover queries and sessions. See the [Live Endpoint Search GraphQL Guide](graphql/live_endpoint_search_graphql_guide.md) and [GraphQL API Reference](graphql_reference.md).

| Member | Path | Typical Methods |
| :--- | :--- | :--- |
| `CATEGORIES` | `/live-discover/v1/queries/categories` | `GET` |
| `CATEGORY_DETAIL` | `/live-discover/v1/queries/categories/{id}` | `GET` |
| `QUERIES` | `/live-discover/v1/queries` | `GET`, `POST` |
| `RUNS` | `/live-discover/v1/queries/runs` | `POST` |
| `RUN_STATUS` | `/live-discover/v1/queries/runs/{id}` | `GET` |
| `RUN_ENDPOINTS` | `/live-discover/v1/queries/runs/{id}/endpoints` | `GET` |
| `RUN_RESULTS` | `/live-discover/v1/queries/runs/{id}/results` | `GET` |

---

### `Mobile` <a id="mobile"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `OPERATING_SYSTEMS` | `/mobile/v1/operating-systems` | `GET` | `fields`, `ids`, `sort`, `page`, `pageSize`, `pageTotal`, `view`, `platform`, `version` |
| `OPERATING_SYSTEM_DETAIL` | `/mobile/v1/operating-systems/{id}` | `GET` | `view`, `fields` |
| `DEVICES` | `/mobile/v1/devices` | `GET`, `POST` | `fields`, `view`, `ids`, `operatingSystemIds`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `platform`, `managementType`, `managedState`, `compliant`, `violationSeverity`, `healthState`, `ownershipType`, `createdBefore`, `createdAfter`, `lastSeenBefore`, `lastSeenAfter`, `deviceGroupIds`, `assignedPersonIds` |
| `DEVICE_DETAIL` | `/mobile/v1/devices/{id}` | `GET`, `PUT`, `DELETE` | `fields`, `view` |
| `DEVICE_PROPERTIES` | `/mobile/v1/devices/{id}/properties` | `GET`, `POST` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `devicePropertyType`, `devicePropertyKey` |
| `DEVICE_PROPERTY_DETAIL` | `/mobile/v1/devices/{id}/properties/{propertyKey}` | `PUT`, `DELETE` | `fields`, `view` |
| `DEVICE_COMPLIANCE_VIOLATIONS` | `/mobile/v1/devices/{id}/compliance-violations` | `GET` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `violationSeverity` |
| `DEVICE_SCAN_RESULTS` | `/mobile/v1/devices/{id}/scan-results` | `GET` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `scanResultType` |
| `DEVICE_POLICIES` | `/mobile/v1/devices/{id}/policies` | `GET` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields` |
| `DEVICE_INSTALLED_APPS` | `/mobile/v1/devices/{id}/installed-apps` | `GET` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `appSource` |
| `DEVICE_LOCATION` | `/mobile/v1/devices/{id}/location` | `GET` | `fields`, `view` |
| `DEVICE_GROUPS` | `/mobile/v1/device-groups` | `GET`, `POST` | `fields`, `view`, `ids`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields` |
| `DEVICE_GROUP_DETAIL` | `/mobile/v1/device-groups/{id}` | `GET`, `PUT`, `DELETE` | `fields`, `view` |
| `ACTIONS` | `/mobile/v1/actions` | `GET` | `fields`, `view`, `sort`, `page`, `pageSize`, `pageTotal`, `ids`, `endpointIds`, `actionType`, `actionState`, `actionError`, `scheduledBefore`, `scheduledAfter`, `executedBefore`, `executedAfter` |
| `ACTION_DETAIL` | `/mobile/v1/actions/{id}` | `GET`, `DELETE` | `fields`, `view` |
| `ACTIONS_SYNC` | `/mobile/v1/actions/sync` | `POST` | `fields`, `view` |
| `ACTIONS_SCAN` | `/mobile/v1/actions/scan` | `POST` | `fields`, `view` |
| `ACTIONS_LOCK` | `/mobile/v1/actions/lock` | `POST` | `fields`, `view` |
| `ACTIONS_WIPE` | `/mobile/v1/actions/wipe` | `POST` | `fields`, `view` |
| `ACTIONS_GET_LOGS` | `/mobile/v1/actions/get-logs` | `POST` | `fields`, `view` |
| `ACTIONS_UNENROLL` | `/mobile/v1/actions/unenroll` | `POST` | `fields`, `view` |
| `ACTIONS_SEND_MESSAGE` | `/mobile/v1/actions/send-message` | `POST` | `fields`, `view` |
| `ACTIONS_LOCATE` | `/mobile/v1/actions/locate` | `POST` | `fields`, `view` |
| `APP_GROUPS` | `/mobile/v1/app-groups` | `GET`, `POST` | `fields`, `view`, `ids`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `platform` |
| `APP_GROUP_DETAIL` | `/mobile/v1/app-groups/{id}` | `GET`, `PATCH`, `DELETE` | `fields`, `view` |
| `POLICIES` | `/mobile/v1/policies` | `GET`, `POST` | `fields`, `view`, `ids`, `sort`, `page`, `pageSize`, `pageTotal`, `search`, `searchFields`, `platform` |
| `POLICY_DETAIL` | `/mobile/v1/policies/{id}` | `GET` | `fields`, `view` |
| `IXM_AUTO_ENROLLMENT` | `/mobile/v1/settings/ixm-auto-enrollment` | `GET`, `POST`, `PUT`, `DELETE` | — |
| `STATIC_SETUP_IXM_AUTO_ENROLLMENT` | `/mobile/v1/static-setup-data/ixm-auto-enrollment` | `GET` | — |

---

### `Siem` <a id="siem"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `EVENTS` | `/siem/v1/events` | `GET` | `limit`, `cursor`, `from_date`, `exclude_types`, `from_date_offset_minutes` |
| `ALERTS` | `/siem/v1/alerts` | `GET` | `limit`, `from_date`, `cursor`, `from_date_offset_minutes` |

---

### `Switch` <a id="switch"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `MAC_FILTERING` | `/switch/v1/settings/mac-filtering` | `GET`, `PUT` | — |
| `TASKS` | `/switch/v1/tasks` | `GET` | `page`, `pageTotal`, `pageSize`, `type`, `fields` |

---

### `Tenancy` <a id="tenancy"></a>
Global host endpoints. `Tenancy.TENANTS` (`/tenants`) automatically routes to `/partner/v1/tenants` or `/organization/v1/tenants` based on authenticated `idType`, or returns the active tenant summary for tenant credentials.

| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `TENANTS` | `/tenants` | `GET` | Routes to `PARTNER_TENANTS` or `ORGANIZATION_TENANTS` |
| `PARTNER_TENANTS` | `/partner/v1/tenants` | `GET`, `POST` | `fields`, `billingType`, `marketplaceIds`, `status`, `ids`, `page`, `pageSize`, `pageTotal`, `managed` |
| `PARTNER_TENANT_DETAIL` | `/partner/v1/tenants/{tenantId}` | `GET`, `PATCH` | `fields` |
| `PARTNER_TENANT_ACCOUNT_AMENDMENTS` | `/partner/v1/tenants/{tenantId}/account-amendments` | `GET`, `POST` | `fields`, `status`, `page`, `pageSize`, `pageTotal` |
| `PARTNER_TENANT_ACCOUNT_AMENDMENT_DETAIL` | `/partner/v1/tenants/{tenantId}/account-amendments/{accountAmendmentId}` | `GET`, `DELETE` | `fields` |
| `PARTNER_TENANT_PRODUCT_SELECTION` | `/partner/v1/tenants/{tenantId}/product-selection` | `POST` | — |
| `PARTNER_ROLES` | `/partner/v1/roles` | `GET`, `POST` | `type`, `principalType`, `fields` |
| `PARTNER_ROLE_DETAIL` | `/partner/v1/roles/{roleId}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `PARTNER_ROLE_PERMISSION_SETS` | `/partner/v1/roles/permission-sets` | `GET` | `fields`, `type`, `product`, `access`, `allowedInCustomRole`, `principalType` |
| `PARTNER_ADMINS` | `/partner/v1/admins` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `sort`, `fields`, `search`, `email`, `roleId`, `withAccessToTenant` |
| `PARTNER_ADMIN_DETAIL` | `/partner/v1/admins/{adminId}` | `GET`, `DELETE` | — |
| `PARTNER_ADMIN_ROLE_ASSIGNMENTS` | `/partner/v1/admins/{adminId}/role-assignments` | `GET`, `POST` | — |
| `PARTNER_ADMIN_ROLE_ASSIGNMENT_DETAIL` | `/partner/v1/admins/{adminId}/role-assignments/{assignmentId}` | `GET`, `DELETE` | — |
| `PARTNER_PROVISIONING_AVAILABLE_PRODUCTS` | `/partner/v1/provisioning/available-products` | `GET` | — |
| `PARTNER_PROVISIONING_DEFAULT_PRODUCTS` | `/partner/v1/provisioning/default-products` | `GET`, `PATCH`, `DELETE` | — |
| `PARTNER_BILLING_USAGE` | `/partner/v1/billing/usage/{year}/{month}` | `GET` | `pageSize`, `pageFromKey`, `pageTotal`, `fields`, `contactEmail`, `accountId` |
| `ORGANIZATION_TENANTS` | `/organization/v1/tenants` | `GET` | `ids`, `page`, `pageSize`, `pageTotal`, `managed` |
| `ORGANIZATION_TENANT_DETAIL` | `/organization/v1/tenants/{tenantId}` | `GET` | — |
| `ORGANIZATION_ADMINS` | `/organization/v1/admins` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `sort`, `fields`, `search`, `email`, `roleId`, `withAccessToTenant` |
| `ORGANIZATION_ADMIN_DETAIL` | `/organization/v1/admins/{adminId}` | `GET`, `DELETE` | — |
| `ORGANIZATION_ADMIN_ROLE_ASSIGNMENTS` | `/organization/v1/admins/{adminId}/role-assignments` | `GET`, `POST` | — |
| `ORGANIZATION_ADMIN_ROLE_ASSIGNMENT_DETAIL` | `/organization/v1/admins/{adminId}/role-assignments/{assignmentId}` | `GET`, `DELETE` | — |
| `ORGANIZATION_ROLES` | `/organization/v1/roles` | `GET`, `POST` | `type`, `principalType`, `fields` |
| `ORGANIZATION_ROLE_DETAIL` | `/organization/v1/roles/{roleId}` | `GET`, `PATCH`, `DELETE` | `fields` |
| `ORGANIZATION_ROLE_PERMISSION_SETS` | `/organization/v1/roles/permission-sets` | `GET` | `fields`, `type`, `product`, `access`, `allowedInCustomRole`, `principalType` |

---

### `UserActivityVerification` <a id="useractivityverification"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `ATTESTATIONS` | `/user-activity-verification/v1/attestations` | `POST` | `fields` |
| `ATTESTATION_DETAIL` | `/user-activity-verification/v1/attestations/{attestationId}` | `GET` | `fields` |

---

### `WebFiltering` <a id="webfiltering"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `PROFILES` | `/web-filters/v1/profiles` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `PROFILE_DETAIL` | `/web-filters/v1/profiles/{id}` | `GET`, `PUT`, `DELETE` | — |
| `PROFILE_CLONE` | `/web-filters/v1/profiles/{profileId}/clone` | `POST` | — |
| `PROFILE_METADATA` | `/web-filters/v1/profiles/metadata` | `GET` | — |
| `SITE_LISTS` | `/web-filters/v1/site-lists` | `GET`, `POST` | `page`, `pageSize`, `pageTotal`, `search` |
| `SITE_LIST_DETAIL` | `/web-filters/v1/site-lists/{id}` | `GET`, `PUT`, `DELETE` | — |
| `SITE_LIST_SITES` | `/web-filters/v1/site-lists/{siteListId}/sites` | `GET`, `POST` | `page`, `pageSize`, `pageTotal` |
| `SITE_LIST_SITE_DETAIL` | `/web-filters/v1/site-lists/{siteListId}/sites/{siteId}` | `DELETE` | — |
| `SITE_LIST_CLONE` | `/web-filters/v1/site-lists/{siteListId}/clone` | `POST` | — |

---

### `WiFi` <a id="wifi"></a>
| Member | Path | Typical Methods | Query Parameters |
| :--- | :--- | :--- | :--- |
| `MAC_FILTERING` | `/wifi/v1/settings/mac-filtering` | `GET`, `PUT` | — |
| `TASKS` | `/wifi/v1/tasks` | `GET` | `page`, `pageTotal`, `pageSize`, `type`, `fields` |

---

### `XdrQuery` <a id="xdrquery"></a>
> [!WARNING]
> **Legacy REST API:** Prefer `GraphQL.TAEGIS` (`search-v1.graphql` / `events-v1.graphql`) for XDR search and telemetry. See the [Events GraphQL Guide](graphql/events_graphql_guide.md) and [GraphQL API Reference](graphql_reference.md).

| Member | Path | Typical Methods |
| :--- | :--- | :--- |
| `CATEGORIES` | `/xdr-query/v1/queries/categories` | `GET` |
| `CATEGORY_DETAIL` | `/xdr-query/v1/queries/categories/{id}` | `GET` |
| `RUNS` | `/xdr-query/v1/queries/runs` | `POST` |
| `RUN_STATUS` | `/xdr-query/v1/queries/runs/{id}` | `GET` |
| `RUN_RESULTS` | `/xdr-query/v1/queries/runs/{id}/results` | `GET` |

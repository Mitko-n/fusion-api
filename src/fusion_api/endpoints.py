"""Declarative Sophos Fusion API endpoint definitions using StrEnum."""

from __future__ import annotations

from enum import StrEnum


class Endpoint(StrEnum):
    """Endpoints for Endpoint Protection, isolation, and policy settings."""

    ENDPOINTS = "/endpoint/v1/endpoints"
    ENDPOINT_DETAIL = "/endpoint/v1/endpoints/{endpointId}"
    ENDPOINTS_DELETE = "/endpoint/v1/endpoints/delete"
    ENDPOINTS_RESTORE = "/endpoint/v1/endpoints/restore"
    ENDPOINT_RESTORE = "/endpoint/v1/endpoints/{endpointId}/restore"
    ADAPTIVE_ATTACK_PROTECTION = "/endpoint/v1/endpoints/{endpointId}/adaptive-attack-protection"
    FORENSIC_LOGS = "/endpoint/v1/endpoints/{endpointId}/forensic-logs"
    FORENSIC_LOG_DETAIL = "/endpoint/v1/endpoints/{endpointId}/forensic-logs/{forensicLogRequestId}"
    MEMORY_DUMPS = "/endpoint/v1/endpoints/{endpointId}/memory-dumps"
    MEMORY_DUMP_DETAIL = "/endpoint/v1/endpoints/{endpointId}/memory-dumps/{memoryDumpRequestId}"
    MAINTENANCE_MODE = "/endpoint/v1/endpoints/{endpointId}/maintenance-mode"
    ISOLATION = "/endpoint/v1/endpoints/{id}/isolation"
    BULK_ISOLATION = "/endpoint/v1/endpoints/isolation"
    SCANS = "/endpoint/v1/endpoints/{id}/scans"
    BULK_SCANS = "/endpoint/v1/endpoints/scans"
    TAMPER_PROTECTION = "/endpoint/v1/endpoints/{id}/tamper-protection"
    BULK_TAMPER_PROTECTION = "/endpoint/v1/endpoints/tamper-protection"
    RESET_HEALTH = "/endpoint/v1/endpoints/reset-health"
    SETTINGS = "/endpoint/v1/settings"
    SETTINGS_ALLOWED_ITEMS = "/endpoint/v1/settings/allowed-items"
    SETTINGS_ALLOWED_ITEM_DETAIL = "/endpoint/v1/settings/allowed-items/{allowedItemId}"
    SETTINGS_BLOCKED_ITEMS = "/endpoint/v1/settings/blocked-items"
    SETTINGS_BLOCKED_ITEM_DETAIL = "/endpoint/v1/settings/blocked-items/{blockedItemId}"
    SETTINGS_DEVICE_SOFTWARE = "/endpoint/v1/settings/device-software"
    SETTINGS_WEB_CONTROL_LOCAL_SITES = "/endpoint/v1/settings/web-control/local-sites"
    SETTINGS_WEB_CONTROL_LOCAL_SITE_DETAIL = "/endpoint/v1/settings/web-control/local-sites/{localSiteId}"
    SETTINGS_WEB_CONTROL_CATEGORIES = "/endpoint/v1/settings/web-control/categories"
    SETTINGS_WEB_CONTROL_TLS_DECRYPTION = "/endpoint/v1/settings/web-control/tls-decryption"
    SETTINGS_WEB_CONTROL_TLS_EXCLUDED_WEBSITES = "/endpoint/v1/settings/web-control/tls-decryption/excluded-websites"
    SETTINGS_TAMPER_PROTECTION = "/endpoint/v1/settings/tamper-protection"
    SETTINGS_EXCLUSIONS_SCANNING = "/endpoint/v1/settings/exclusions/scanning"
    SETTINGS_EXCLUSION_SCANNING_DETAIL = "/endpoint/v1/settings/exclusions/scanning/{exclusionId}"
    SETTINGS_EXPLOIT_MITIGATION_DETECTED = "/endpoint/v1/settings/exploit-mitigation/detected-exploits"
    SETTINGS_EXPLOIT_MITIGATION_DETECTED_DETAIL = (
        "/endpoint/v1/settings/exploit-mitigation/detected-exploits/{detectedExploitId}"
    )
    SETTINGS_EXPLOIT_MITIGATION_CATEGORIES = "/endpoint/v1/settings/exploit-mitigation/categories"
    SETTINGS_EXPLOIT_MITIGATION_APPLICATIONS = "/endpoint/v1/settings/exploit-mitigation/applications"
    SETTINGS_EXPLOIT_MITIGATION_APPLICATION_DETAIL = (
        "/endpoint/v1/settings/exploit-mitigation/applications/{exploitMitigationApplicationId}"
    )
    SETTINGS_EXCLUSIONS_IPS = "/endpoint/v1/settings/exclusions/intrusion-prevention"
    SETTINGS_EXCLUSION_IPS_DETAIL = "/endpoint/v1/settings/exclusions/intrusion-prevention/{exclusionId}"
    SETTINGS_EXCLUSIONS_ISOLATION = "/endpoint/v1/settings/exclusions/isolation"
    SETTINGS_EXCLUSION_ISOLATION_DETAIL = "/endpoint/v1/settings/exclusions/isolation/{exclusionId}"
    SETTINGS_PERIPHERAL_CONTROL_PERIPHERALS = "/endpoint/v1/settings/peripheral-control/peripherals"
    SETTINGS_PERIPHERAL_CONTROL_PERIPHERAL_DETAIL = (
        "/endpoint/v1/settings/peripheral-control/peripherals/{peripheralId}"
    )
    SETTINGS_MIGRATION = "/endpoint/v1/settings/migration"
    SETTINGS_EVENT_JOURNAL = "/endpoint/v1/settings/event-journal/{endpointType}"
    BLOCKED_ADDRESSES = "/endpoint/v1/settings/blocked-addresses"
    BLOCKED_ADDRESSES_BULK = "/endpoint/v1/settings/blocked-addresses/bulk"
    BLOCKED_ADDRESSES_DELETE = "/endpoint/v1/settings/blocked-addresses/bulk/delete"
    POLICY_SUMMARY = "/endpoint/v1/endpoints/{id}/policy-summary"
    POLICIES = "/endpoint/v1/policies"
    POLICIES_SETTINGS = "/endpoint/v1/policies/settings"
    POLICY_DETAIL = "/endpoint/v1/policies/{id}"
    POLICY_SETTINGS = "/endpoint/v1/policies/{policyId}/settings"
    POLICY_SETTINGS_RESET = "/endpoint/v1/policies/{policyId}/settings/reset"
    POLICY_SETTING_DETAIL = "/endpoint/v1/policies/{policyId}/settings/{settingKey}"
    POLICY_SETTING_RESET = "/endpoint/v1/policies/{policyId}/settings/{settingKey}/reset"
    POLICY_CLONE = "/endpoint/v1/policies/{policyId}/clone"
    POLICY_BASE = "/endpoint/v1/policies/{policyType}/base"
    POLICY_BASE_SETTINGS = "/endpoint/v1/policies/{policyType}/base/settings"
    POLICY_BASE_SETTINGS_RESET = "/endpoint/v1/policies/{policyType}/base/settings/reset"
    POLICY_BASE_SETTING_DETAIL = "/endpoint/v1/policies/{policyType}/base/settings/{settingKey}"
    POLICY_BASE_SETTING_RESET = "/endpoint/v1/policies/{policyType}/base/settings/{settingKey}/reset"
    POLICY_BASE_CLONE = "/endpoint/v1/policies/{policyType}/base/clone"
    GROUPS = "/endpoint/v1/endpoint-groups"
    GROUP_TYPES = "/endpoint/v1/endpoint-groups/types/{groupType}"
    GROUP_DETAIL = "/endpoint/v1/endpoint-groups/{id}"
    GROUP_ENDPOINTS = "/endpoint/v1/endpoint-groups/{groupId}/endpoints"
    GROUP_ENDPOINT_DETAIL = "/endpoint/v1/endpoint-groups/{groupId}/endpoints/{endpointId}"
    GROUP_ENDPOINTS_BULK = "/endpoint/v1/endpoint-groups/endpoints"
    MIGRATIONS = "/endpoint/v1/migrations"
    MIGRATION_DETAIL = "/endpoint/v1/migrations/{migrationJobId}"
    MIGRATION_ENDPOINTS = "/endpoint/v1/migrations/{migrationJobId}/endpoints"
    SOFTWARE_PACKAGES_RECOMMENDED = "/endpoint/v1/software/packages/recommended"
    SOFTWARE_PACKAGES_STATIC = "/endpoint/v1/software/packages/static"
    SOFTWARE_PACKAGE_STATIC_DETAIL = "/endpoint/v1/software/packages/static/{staticPackageId}"
    SOFTWARE_PACKAGE_STATIC_ADD = "/endpoint/v1/software/packages/static/{staticPackageId}/add"
    SOFTWARE_COMMENTS = "/endpoint/v1/software/comments"
    SOFTWARE_COMMENT_DETAIL = "/endpoint/v1/software/comments/{staticPackageId}"
    DOWNLOADS = "/endpoint/v1/downloads"
    DOWNLOADS_HELM_VALUES = "/endpoint/v1/downloads/helm/values"
    UPDATE_CHECKS = "/endpoint/v1/endpoints/{id}/update-checks"
    TAGS_ASSIGNMENT = "/endpoint/v1/tags/assignment"


class Firewall(StrEnum):
    """Endpoints for Firewall Management and configuration."""

    FIREWALLS = "/firewall/v1/firewalls"
    FIREWALL_DETAIL = "/firewall/v1/firewalls/{firewallId}"
    FIREWALL_ACTION = "/firewall/v1/firewalls/{firewallId}/action"
    FIRMWARE_UPGRADE_CHECK = "/firewall/v1/firewalls/actions/firmware-upgrade-check"
    FIRMWARE_UPGRADE = "/firewall/v1/firewalls/actions/firmware-upgrade"
    GROUPS = "/firewall/v1/firewall-groups"
    GROUP_DETAIL = "/firewall/v1/firewall-groups/{id}"
    GROUP_SYNC_STATUS = "/firewall/v1/firewall-groups/{groupId}/firewalls/sync-status"
    BACKUPS = "/firewall/v1/firewalls/{id}/backups"
    UPGRADES = "/firewall/v1/firewalls/{id}/upgrades"
    FIRMWARE_VERSIONS = "/firewall/v1/firmware-versions"
    CONFIG_EXPORT = "/firewall/v1/firewall-config/firewalls/{firewallId}/export"
    CONFIG_IMPORT = "/firewall/v1/firewall-config/firewalls/import"
    CONFIG_IMPORT_UPLOAD_COMPLETE = "/firewall/v1/firewall-config/firewalls/import/{transactionId}/upload-complete"
    CONFIG_TRANSACTION = "/firewall/v1/firewall-config/firewalls/transactions/{transactionId}"
    FIREWALL_TRANSACTION = "/firewall/v1/firewall-config/firewalls/{firewallId}/transactions/{transactionId}"
    MDR_THREAT_FEED = "/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed"
    MDR_THREAT_FEED_SETTINGS = "/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/settings"
    MDR_THREAT_FEED_INDICATORS = "/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators"
    MDR_THREAT_FEED_INDICATORS_DELETE = (
        "/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators/delete"
    )
    MDR_THREAT_FEED_INDICATORS_SEARCH = (
        "/firewall/v1/firewall-config/firewalls/{firewallId}/mdr-threat-feed/indicators/search"
    )


class AccountHealthCheck(StrEnum):
    """Endpoints for Account Health Check."""

    HEALTH_CHECK = "/account-health-check/v1/health-check"
    SNOOZE = "/account-health-check/v1/snooze"
    UNSNOOZE = "/account-health-check/v1/unsnooze"
    SCORES_HISTORICAL = "/account-health-check/v1/scores/historical"
    SCORES_REGIONAL = "/account-health-check/v1/scores/regional"


class Audit(StrEnum):
    """Endpoints for Audit Logging and activity records."""

    AUDIT_EVENTS = "/audit/v1/audit-events"
    LOGS = "/audit/v1/audit-events"


class Cases(StrEnum):
    """[Legacy REST API] Endpoints for Cases and incidents. Prefer `GraphQL.TAEGIS` (`cases-v2.graphql`)."""

    CASES = "/cases/v1/cases"
    CASE_DETAIL = "/cases/v1/cases/{id}"
    CASE_DETECTIONS = "/cases/v1/cases/{id}/detections"
    CASE_IMPACTED_ENTITIES = "/cases/v1/cases/{id}/impacted-entities"
    CASE_MITRE_SUMMARY = "/cases/v1/cases/{id}/mitre-attack-summary"


class Common(StrEnum):
    """Endpoints for Common service operations (alerts, users, roles, etc.)."""

    ALERTS = "/common/v1/alerts"
    ALERTS_SEARCH = "/common/v1/alerts/search"
    ALERT_DETAIL = "/common/v1/alerts/{id}"
    ALERT_ACTIONS = "/common/v1/alerts/{id}/actions"
    ADMINS = "/common/v1/admins"
    ADMIN_DETAIL = "/common/v1/admins/{adminId}"
    ADMIN_ROLE_ASSIGNMENTS = "/common/v1/admins/{adminId}/role-assignments"
    ADMIN_ROLE_ASSIGNMENT_DETAIL = "/common/v1/admins/{adminId}/role-assignments/{assignmentId}"
    USERS = "/common/v1/directory/users"
    USER_DETAIL = "/common/v1/directory/users/{id}"
    USER_GROUPS_MEMBERSHIPS = "/common/v1/directory/users/{userId}/groups"
    USER_GROUP_MEMBERSHIP = "/common/v1/directory/users/{userId}/groups/{groupId}"
    USER_GROUPS = "/common/v1/directory/user-groups"
    USER_GROUP_DETAIL = "/common/v1/directory/user-groups/{groupId}"
    USER_GROUP_USERS = "/common/v1/directory/user-groups/{groupId}/users"
    USER_GROUP_USER_DETAIL = "/common/v1/directory/user-groups/{groupId}/users/{userId}"
    ADMIN_ROLES = "/common/v1/directory/admin-roles"
    ROLES = "/common/v1/roles"
    ROLE_DETAIL = "/common/v1/roles/{roleId}"
    ROLE_PERMISSION_SETS = "/common/v1/roles/permission-sets"


class Email(StrEnum):
    """Endpoints for Email Security operations."""

    MAILBOXES = "/email/v1/mailboxes"
    MAILBOX_DETAIL = "/email/v1/mailboxes/{id}"
    MAILBOXES_BULK = "/email/v1/mailboxes/bulk"
    MAILBOXES_DELETE = "/email/v1/mailboxes/delete"
    MAILBOX_ALIASES = "/email/v1/mailboxes/{id}/aliases"
    MAILBOX_DELEGATES = "/email/v1/mailboxes/{id}/delegates"
    MAILBOX_DISTRIBUTION_LIST_OWNERS = "/email/v1/mailboxes/{id}/distribution-list-owners"
    MAILBOX_BULKSENDER_PRIVILEGE_REQUEST = "/email/v1/mailboxes/{id}/bulksender-privilege-request"
    MESSAGE_CLAWBACK = "/email/v1/messages/{id}/clawback"
    MESSAGE_STATUS = "/email/v1/messages/{id}/status"
    POLICY_RULES = "/email/v1/policies/rules"
    QUARANTINE_SEARCH = "/email/v1/quarantine/messages/search"
    QUARANTINE_DELETE = "/email/v1/quarantine/messages/delete"
    QUARANTINE_RELEASE = "/email/v1/quarantine/messages/release"
    QUARANTINE_MESSAGE_PREVIEW = "/email/v1/quarantine/messages/{id}/preview"
    QUARANTINE_MESSAGE_URLS = "/email/v1/quarantine/messages/{id}/urls"
    QUARANTINE_MESSAGE_ATTACHMENTS = "/email/v1/quarantine/messages/{id}/attachments"
    QUARANTINE_MESSAGE_ATTACHMENTS_STRIP = "/email/v1/quarantine/messages/{id}/attachments/strip"
    QUARANTINE_MESSAGE_ATTACHMENTS_REATTACH = "/email/v1/quarantine/messages/{id}/attachments/reattach"
    QUARANTINE_MESSAGE_ATTACHMENTS_DOWNLOAD = "/email/v1/quarantine/messages/{id}/attachments/download"
    QUARANTINE_DOWNLOAD_STATUS = "/email/v1/quarantine/downloads/{downloadId}/status"
    POST_DELIVERY_QUARANTINE_SEARCH = "/email/v1/post-delivery-quarantine/messages/search"
    POST_DELIVERY_QUARANTINE_RELEASE = "/email/v1/post-delivery-quarantine/messages/release"
    POST_DELIVERY_QUARANTINE_DELETE = "/email/v1/post-delivery-quarantine/messages/delete"
    POST_DELIVERY_QUARANTINE_MESSAGE_PREVIEW = "/email/v1/post-delivery-quarantine/messages/{id}/preview"
    POST_DELIVERY_QUARANTINE_MESSAGE_ATTACHMENTS = "/email/v1/post-delivery-quarantine/messages/{id}/attachments"
    POST_DELIVERY_QUARANTINE_MESSAGE_ATTACHMENTS_DOWNLOAD = (
        "/email/v1/post-delivery-quarantine/messages/{id}/attachments/download"
    )
    POST_DELIVERY_QUARANTINE_DOWNLOAD_STATUS = "/email/v1/post-delivery-quarantine/downloads/{downloadId}/status"
    SMIME_CONFIG = "/email/v1/smime/config"
    SMIME_CONFIG_DELETE = "/email/v1/smime/config/{deleteToken}"
    SMIME_USERS_INTERNAL = "/email/v1/smime/users/internal"
    SMIME_USERS_INTERNAL_CERT = "/email/v1/smime/users/internal/certificate"
    SMIME_USERS_INTERNAL_CERT_DETAIL = "/email/v1/smime/users/internal/certificate/{fingerprint}"
    SMIME_USERS_EXTERNAL = "/email/v1/smime/users/external"
    SMIME_USERS_EXTERNAL_CERT = "/email/v1/smime/users/external/certificate"
    SMIME_USERS_EXTERNAL_CERT_DETAIL = "/email/v1/smime/users/external/certificate/{fingerprint}"
    SMIME_INTERNAL_CA = "/email/v1/smime/ca/internal"
    SMIME_INTERNAL_CA_CERT = "/email/v1/smime/ca/internal/certificate"
    SMIME_EXTERNAL_CAS = "/email/v1/smime/cas/external"
    SMIME_EXTERNAL_CA_CERT = "/email/v1/smime/cas/external/certificate"
    SMIME_EXTERNAL_CA_CERT_DETAIL = "/email/v1/smime/cas/external/certificate/{fingerprint}"


class Detections(StrEnum):
    """[Legacy REST API] Endpoints for Threat Detections. Prefer `GraphQL.TAEGIS` (`detections-v2.graphql`)."""

    DETECTIONS = "/detections/v1/detections"
    DETECTION_DETAIL = "/detections/v1/detections/{id}"


class DnsProtection(StrEnum):
    """Endpoints for DNS Protection and policy configuration."""

    LOCATIONS = "/dns-protection/v2/locations"
    LOCATION_DETAIL = "/dns-protection/v2/locations/{id}"
    POLICIES = "/dns-protection/v2/policies"
    POLICY_DETAIL = "/dns-protection/v2/policies/{id}"
    INTERNAL_DOMAINS = "/dns-protection/v2/internal-domains"
    CUSTOM_DOMAINS = "/dns-protection/v2/custom-domains"
    CUSTOM_DOMAIN_DETAIL = "/dns-protection/v2/custom-domains/{id}"


class LiveDiscover(StrEnum):
    """[Legacy REST API] Endpoints for Live Discover queries. Prefer `GraphQL.TAEGIS` (`live-endpoint-search-v1.graphql`)."""

    CATEGORIES = "/live-discover/v1/queries/categories"
    CATEGORY_DETAIL = "/live-discover/v1/queries/categories/{id}"
    QUERIES = "/live-discover/v1/queries"
    RUNS = "/live-discover/v1/queries/runs"
    RUN_STATUS = "/live-discover/v1/queries/runs/{id}"
    RUN_ENDPOINTS = "/live-discover/v1/queries/runs/{id}/endpoints"
    RUN_RESULTS = "/live-discover/v1/queries/runs/{id}/results"


class Siem(StrEnum):
    """Endpoints for SIEM Integration data retrieval."""

    EVENTS = "/siem/v1/events"
    ALERTS = "/siem/v1/alerts"


class Tenancy(StrEnum):
    """Endpoints for Partner and Organization multi-tenant management."""

    TENANTS = "/tenants"
    PARTNER_TENANTS = "/partner/v1/tenants"
    PARTNER_TENANT_DETAIL = "/partner/v1/tenants/{tenantId}"
    PARTNER_TENANT_ACCOUNT_AMENDMENTS = "/partner/v1/tenants/{tenantId}/account-amendments"
    PARTNER_TENANT_ACCOUNT_AMENDMENT_DETAIL = "/partner/v1/tenants/{tenantId}/account-amendments/{accountAmendmentId}"
    PARTNER_TENANT_PRODUCT_SELECTION = "/partner/v1/tenants/{tenantId}/product-selection"
    PARTNER_ROLES = "/partner/v1/roles"
    PARTNER_ROLE_DETAIL = "/partner/v1/roles/{roleId}"
    PARTNER_ROLE_PERMISSION_SETS = "/partner/v1/roles/permission-sets"
    PARTNER_ADMINS = "/partner/v1/admins"
    PARTNER_ADMIN_DETAIL = "/partner/v1/admins/{adminId}"
    PARTNER_ADMIN_ROLE_ASSIGNMENTS = "/partner/v1/admins/{adminId}/role-assignments"
    PARTNER_ADMIN_ROLE_ASSIGNMENT_DETAIL = "/partner/v1/admins/{adminId}/role-assignments/{assignmentId}"
    PARTNER_PROVISIONING_AVAILABLE_PRODUCTS = "/partner/v1/provisioning/available-products"
    PARTNER_PROVISIONING_DEFAULT_PRODUCTS = "/partner/v1/provisioning/default-products"
    PARTNER_BILLING_USAGE = "/partner/v1/billing/usage/{year}/{month}"
    ORGANIZATION_TENANTS = "/organization/v1/tenants"
    ORGANIZATION_TENANT_DETAIL = "/organization/v1/tenants/{tenantId}"
    ORGANIZATION_ADMINS = "/organization/v1/admins"
    ORGANIZATION_ADMIN_DETAIL = "/organization/v1/admins/{adminId}"
    ORGANIZATION_ADMIN_ROLE_ASSIGNMENTS = "/organization/v1/admins/{adminId}/role-assignments"
    ORGANIZATION_ADMIN_ROLE_ASSIGNMENT_DETAIL = "/organization/v1/admins/{adminId}/role-assignments/{assignmentId}"
    ORGANIZATION_ROLES = "/organization/v1/roles"
    ORGANIZATION_ROLE_DETAIL = "/organization/v1/roles/{roleId}"
    ORGANIZATION_ROLE_PERMISSION_SETS = "/organization/v1/roles/permission-sets"


class WebFiltering(StrEnum):
    """Endpoints for Web Filtering profiles and policies."""

    PROFILES = "/web-filters/v1/profiles"
    PROFILE_DETAIL = "/web-filters/v1/profiles/{id}"
    PROFILE_CLONE = "/web-filters/v1/profiles/{profileId}/clone"
    PROFILE_METADATA = "/web-filters/v1/profiles/metadata"
    SITE_LISTS = "/web-filters/v1/site-lists"
    SITE_LIST_DETAIL = "/web-filters/v1/site-lists/{id}"
    SITE_LIST_SITES = "/web-filters/v1/site-lists/{siteListId}/sites"
    SITE_LIST_SITE_DETAIL = "/web-filters/v1/site-lists/{siteListId}/sites/{siteId}"
    SITE_LIST_CLONE = "/web-filters/v1/site-lists/{siteListId}/clone"


class XdrQuery(StrEnum):
    """[Legacy REST API] Endpoints for XDR Data Lake telemetry queries. Prefer `GraphQL.TAEGIS` (`search-v1.graphql` / `events-v1.graphql`)."""

    CATEGORIES = "/xdr-query/v1/queries/categories"
    CATEGORY_DETAIL = "/xdr-query/v1/queries/categories/{id}"
    RUNS = "/xdr-query/v1/queries/runs"
    RUN_STATUS = "/xdr-query/v1/queries/runs/{id}"
    RUN_RESULTS = "/xdr-query/v1/queries/runs/{id}/results"


class GraphQL(StrEnum):
    """GraphQL API endpoints."""

    TAEGIS = "https://api.taegis.sophos.com/graphql"


class BusinessAutomation(StrEnum):
    """Endpoints for Business Automation (quotes and pricing)."""

    QUOTES = "/business-automation/v1/quotes"
    QUOTE_DETAIL = "/business-automation/v1/quotes/{proposalNumber}"
    PARTNERS_LEVEL = "/business-automation/v1/partners/level"
    PRICING = "/business-automation/v1/pricing"


class Mobile(StrEnum):
    """Endpoints for Sophos Mobile device and app management."""

    OPERATING_SYSTEMS = "/mobile/v1/operating-systems"
    OPERATING_SYSTEM_DETAIL = "/mobile/v1/operating-systems/{id}"
    DEVICES = "/mobile/v1/devices"
    DEVICE_DETAIL = "/mobile/v1/devices/{id}"
    DEVICE_PROPERTIES = "/mobile/v1/devices/{id}/properties"
    DEVICE_PROPERTY_DETAIL = "/mobile/v1/devices/{id}/properties/{propertyKey}"
    DEVICE_COMPLIANCE_VIOLATIONS = "/mobile/v1/devices/{id}/compliance-violations"
    DEVICE_SCAN_RESULTS = "/mobile/v1/devices/{id}/scan-results"
    DEVICE_POLICIES = "/mobile/v1/devices/{id}/policies"
    DEVICE_INSTALLED_APPS = "/mobile/v1/devices/{id}/installed-apps"
    DEVICE_LOCATION = "/mobile/v1/devices/{id}/location"
    DEVICE_GROUPS = "/mobile/v1/device-groups"
    DEVICE_GROUP_DETAIL = "/mobile/v1/device-groups/{id}"
    ACTIONS = "/mobile/v1/actions"
    ACTION_DETAIL = "/mobile/v1/actions/{id}"
    ACTIONS_SYNC = "/mobile/v1/actions/sync"
    ACTIONS_SCAN = "/mobile/v1/actions/scan"
    ACTIONS_LOCK = "/mobile/v1/actions/lock"
    ACTIONS_WIPE = "/mobile/v1/actions/wipe"
    ACTIONS_GET_LOGS = "/mobile/v1/actions/get-logs"
    ACTIONS_UNENROLL = "/mobile/v1/actions/unenroll"
    ACTIONS_SEND_MESSAGE = "/mobile/v1/actions/send-message"
    ACTIONS_LOCATE = "/mobile/v1/actions/locate"
    APP_GROUPS = "/mobile/v1/app-groups"
    APP_GROUP_DETAIL = "/mobile/v1/app-groups/{id}"
    POLICIES = "/mobile/v1/policies"
    POLICY_DETAIL = "/mobile/v1/policies/{id}"
    IXM_AUTO_ENROLLMENT = "/mobile/v1/settings/ixm-auto-enrollment"
    STATIC_SETUP_IXM_AUTO_ENROLLMENT = "/mobile/v1/static-setup-data/ixm-auto-enrollment"


class Switch(StrEnum):
    """Endpoints for Sophos Switch management."""

    MAC_FILTERING = "/switch/v1/settings/mac-filtering"
    TASKS = "/switch/v1/tasks"


class UserActivityVerification(StrEnum):
    """Endpoints for User Activity Verification attestations."""

    ATTESTATIONS = "/user-activity-verification/v1/attestations"
    ATTESTATION_DETAIL = "/user-activity-verification/v1/attestations/{attestationId}"


class WiFi(StrEnum):
    """Endpoints for Sophos Wireless (Wi-Fi) management."""

    MAC_FILTERING = "/wifi/v1/settings/mac-filtering"
    TASKS = "/wifi/v1/tasks"


class Accounts(StrEnum):
    """Endpoints for Account Management (access tokens; global host)."""

    ACCESS_TOKENS = "/accounts/v1/access-tokens"
    ACCESS_TOKEN_DETAIL = "/accounts/v1/access-tokens/{tokenId}"


class CloudSecurity(StrEnum):
    """Endpoints for Cloud Security runtime detection profiles."""

    PROFILES = "/cloud-security/v1/profiles"
    PROFILE_DETAIL = "/cloud-security/v1/profiles/{profileId}"
    PROFILE_DEFAULT_CONTENTS = "/cloud-security/v1/profiles/default-contents"


class Licensing(StrEnum):
    """Endpoints for Account and Firewall Licensing (global host)."""

    LICENSES = "/licenses/v1/licenses"
    FIREWALLS = "/licenses/v1/licenses/firewalls"


__all__ = [
    "AccountHealthCheck",
    "Accounts",
    "Audit",
    "BusinessAutomation",
    "Cases",
    "CloudSecurity",
    "Common",
    "Detections",
    "DnsProtection",
    "Email",
    "Endpoint",
    "Firewall",
    "GraphQL",
    "Licensing",
    "LiveDiscover",
    "Mobile",
    "Siem",
    "Switch",
    "Tenancy",
    "UserActivityVerification",
    "WebFiltering",
    "WiFi",
    "XdrQuery",
]

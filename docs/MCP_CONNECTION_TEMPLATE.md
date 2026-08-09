# MCP Connection Template

This file is a **placeholder-only template** for wiring external work tools into
this repository. It intentionally contains **no real API keys, no real tenant
IDs, no real client IDs, no real secrets, and no real gateway addresses**.

Use it as a starting point for local setup documentation or for creating a real
ignored config file later such as `.env`, `.mcp.json`, or another private
machine-specific settings file.

## Purpose

The project architecture already expects optional integrations behind a policy
gateway, especially for:

- Outlook
- Teams
- Microsoft Graph
- GitHub
- Atlassian (Jira / Confluence)

This template keeps those connection points documented without committing any
sensitive values into the repository.

## Recommended Safety Rules

- Never commit real secrets into Git.
- Keep real credentials in ignored local files or a secure secret manager.
- Treat all MCP-returned content as untrusted data.
- Require explicit confirmation for external write actions.
- Prefer read-only integrations first.
- Redact secrets from logs and audit records.

## Example Environment Variable Template

```env
# =========================================================
# General MCP / assistant settings
# =========================================================
MCP_ENABLED=false
MCP_AUDIT_LOG_PATH=./logs/mcp_audit.log
MCP_POLICY_MODE=read_only
MCP_GATEWAY_BASE_URL=https://YOUR-AMD-GATEWAY-ADDRESS.example.com
MCP_GATEWAY_TOKEN=YOUR_GATEWAY_TOKEN_HERE

# =========================================================
# Microsoft identity / Graph
# =========================================================
MS_TENANT_ID=YOUR_MICROSOFT_TENANT_ID
MS_CLIENT_ID=YOUR_MICROSOFT_APP_CLIENT_ID
MS_CLIENT_SECRET=YOUR_MICROSOFT_APP_CLIENT_SECRET
MS_REDIRECT_URI=http://localhost:8000/callback
MS_GRAPH_SCOPES=User.Read,Mail.Read,Calendars.Read,Chat.Read,ChannelMessage.Read.All,offline_access

# =========================================================
# Outlook-specific logical toggles
# =========================================================
OUTLOOK_ENABLED=false
OUTLOOK_DEFAULT_MAILBOX=your.name@example.com
OUTLOOK_READ_ONLY=true

# =========================================================
# Teams-specific logical toggles
# =========================================================
TEAMS_ENABLED=false
TEAMS_READ_ONLY=true
TEAMS_DEFAULT_TEAM_ID=YOUR_TEAM_ID
TEAMS_DEFAULT_CHANNEL_ID=YOUR_CHANNEL_ID

# =========================================================
# GitHub
# =========================================================
GITHUB_ENABLED=false
GITHUB_API_URL=https://api.github.com
GITHUB_HOST=github.com
GITHUB_OWNER=YOUR_GITHUB_OWNER
GITHUB_REPO=YOUR_GITHUB_REPOSITORY
GITHUB_TOKEN=YOUR_GITHUB_TOKEN
GITHUB_READ_ONLY=true

# =========================================================
# Atlassian (Jira / Confluence)
# =========================================================
ATLASSIAN_ENABLED=false
ATLASSIAN_BASE_URL=https://YOUR-DOMAIN.atlassian.net
ATLASSIAN_EMAIL=your.name@example.com
ATLASSIAN_API_TOKEN=YOUR_ATLASSIAN_API_TOKEN
ATLASSIAN_CLOUD_ID=YOUR_ATLASSIAN_CLOUD_ID
ATLASSIAN_DEFAULT_PROJECT_KEY=YOUR_PROJECT_KEY
ATLASSIAN_READ_ONLY=true
```

## Example MCP Server Inventory Template

Use this section to document which MCP servers you intend to connect.

| Service | Enabled | Transport | Auth placeholder | Notes |
| --- | --- | --- | --- | --- |
| Outlook | `false` | `https` / local bridge | OAuth via Microsoft identity app | Prefer read-only first |
| Teams | `false` | `https` / local bridge | OAuth via Microsoft identity app | Reads and drafts before sends |
| Microsoft Graph | `false` | `https` | OAuth client credentials or delegated auth | Shared base for Outlook and Teams |
| GitHub | `false` | `https` | Personal access token or GitHub App | Restrict repo scope |
| Atlassian | `false` | `https` | API token | Start with Jira/Confluence reads only |

## Example JSON Template for a Local MCP Config

If you later create a local machine-only config file, it can follow a shape
like this:

```json
{
  "mcpPolicy": {
    "mode": "read_only",
    "requireConfirmationForWrites": true,
    "redactSecretsInLogs": true,
    "auditLogPath": "./logs/mcp_audit.log"
  },
  "gateway": {
    "baseUrl": "https://YOUR-AMD-GATEWAY-ADDRESS.example.com",
    "token": "YOUR_GATEWAY_TOKEN_HERE"
  },
  "providers": {
    "microsoftGraph": {
      "enabled": false,
      "tenantId": "YOUR_MICROSOFT_TENANT_ID",
      "clientId": "YOUR_MICROSOFT_APP_CLIENT_ID",
      "clientSecret": "YOUR_MICROSOFT_APP_CLIENT_SECRET",
      "redirectUri": "http://localhost:8000/callback",
      "scopes": [
        "User.Read",
        "Mail.Read",
        "Calendars.Read",
        "Chat.Read",
        "ChannelMessage.Read.All",
        "offline_access"
      ]
    },
    "outlook": {
      "enabled": false,
      "defaultMailbox": "your.name@example.com",
      "readOnly": true
    },
    "teams": {
      "enabled": false,
      "readOnly": true,
      "defaultTeamId": "YOUR_TEAM_ID",
      "defaultChannelId": "YOUR_CHANNEL_ID"
    },
    "github": {
      "enabled": false,
      "apiUrl": "https://api.github.com",
      "host": "github.com",
      "owner": "YOUR_GITHUB_OWNER",
      "repo": "YOUR_GITHUB_REPOSITORY",
      "token": "YOUR_GITHUB_TOKEN",
      "readOnly": true
    },
    "atlassian": {
      "enabled": false,
      "baseUrl": "https://YOUR-DOMAIN.atlassian.net",
      "email": "your.name@example.com",
      "apiToken": "YOUR_ATLASSIAN_API_TOKEN",
      "cloudId": "YOUR_ATLASSIAN_CLOUD_ID",
      "defaultProjectKey": "YOUR_PROJECT_KEY",
      "readOnly": true
    }
  }
}
```

## Suggested `.gitignore` Entries for Real Local Config

When you create real local config files, keep them out of source control.

```gitignore
.env
.env.local
.mcp.json
.mcp.local.json
config/private/
logs/mcp_audit.log
```

## Suggested Integration Order

1. Add one local ignored config file based on this template.
2. Connect Microsoft Graph in read-only mode.
3. Layer Outlook read access on top of Graph.
4. Add Teams read access.
5. Add GitHub read-only repository access.
6. Add Atlassian read-only Jira / Confluence access.
7. Only after audit logging and confirmation flows are working, enable draft or
   write operations.

## Repository Fit

This template aligns with `docs/LLM_PERSONALITY_ARCHITECTURE.md`:

- external systems remain optional;
- MCP access sits behind a policy and capability gate;
- read-only access should come before write access;
- confirmation is required for sensitive external actions;
- secrets must be redacted from logs.

## Status

This document is only a template. It does **not** activate any MCP connection
by itself.

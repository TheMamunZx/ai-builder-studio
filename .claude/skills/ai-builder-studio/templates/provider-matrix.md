# Provider & Model Matrix

Record only capabilities verified against current official provider docs and local configuration. Leave unverified cells as `UNVERIFIED`.

| Role | Provider | Model ID | Context Window | Streaming | Structured Output | Tool Calling | Modalities | Cost Tier | Rate Limits (RPM / TPM) | Fallback For | Data / Retention Policy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Primary | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | yes / no | JSON Schema / no | yes / no | text | low / med / high | `UNVERIFIED` | — | `UNVERIFIED` |
| Fast / Router | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | yes / no | JSON Schema / no | yes / no | text | low / med / high | `UNVERIFIED` | Simple / high-volume | `UNVERIFIED` |
| Fallback | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | yes / no | JSON Schema / no | yes / no | text | low / med / high | `UNVERIFIED` | Primary outage / 429 | `UNVERIFIED` |
| Embedding / Rerank | `UNVERIFIED` | `UNVERIFIED` | `UNVERIFIED` | n/a | n/a | n/a | text | low / med / high | `UNVERIFIED` | — | `UNVERIFIED` |

## Verification notes
- Date verified: `YYYY-MM-DD`
- Credentials env var names (never commit values): `PROVIDER_API_KEY`
- Known deprecations or region restrictions: `None verified`

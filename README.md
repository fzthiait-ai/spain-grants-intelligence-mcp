# Spain Grants Intelligence MCP

Search 500,000+ Spanish government grants and subsidies directly from the official BDNS database.

**No API key required.** Data source: [BDNS — Base de Datos Nacional de Subvenciones](https://www.infosubvenciones.es/bdnstrans/GE/es/inicio) — official Spanish government open data under Law 37/2007.

## Tools

- **get_recent_grants** — Latest grant calls published in Spain (all levels of government)
- **search_grants** — Search open grant calls by keyword, region, level (national/regional/local/EU), and amount range
- **search_awarded_grants** — Find concessions already awarded to specific companies or beneficiaries
- **get_grant_by_number** — Full details of a specific grant call by BDNS number
- **grants_snapshot** — One-call complete overview: recent grants + topic search results

## Example queries

- "What are the latest government grants in Spain?"
- "Find grants for AI and technology companies in Catalonia"
- "Search for renewable energy subsidies over €100,000"
- "What grants has company X received from the Spanish government?"
- "Find EU-funded grants for startups in Madrid"
- "Get full details for BDNS grant number 774221"
- "What innovation subsidies are available in Valencia?"

## Data coverage

- 500,000+ grant calls since 2012 (national, regional, local, EU)
- Real-time data — updated daily by all Spanish public administrations
- All levels: Estatal (national), Autonómica (regional), Local, Europeo
- Awarded concessions: who got the money, how much, when
- Beneficiary eligibility categories
- Grant amounts, deadlines, regulatory basis
- Links to full official BDNS call pages

## Use cases

- Business consultants checking funding opportunities for clients
- Startups searching for non-dilutive public funding
- Researchers finding grants in their field
- AI agents that need to advise on Spanish government subsidies
- Grant writing services tracking new calls

## Data source & legal

All data is from [BDNS (Base de Datos Nacional de Subvenciones)](https://www.infosubvenciones.es/bdnstrans/), the official Spanish government grants database managed by the Ministry of Finance. Public domain data under [Law 37/2007](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19814) on reuse of public sector information. No authentication required.

---
## Install & Access
**Smithery** — works with Claude, Cursor, Windsurf, and all MCP clients:
```bash
npx -y @smithery/cli install @fzth-ia-it/spain-grants-intelligence-mcp --client claude
```
[![Smithery](https://smithery.ai/badge/@fzth-ia-it/spain-grants-intelligence-mcp)](https://smithery.ai/server/@fzth-ia-it/spain-grants-intelligence-mcp)

**MCPize** — hosted, managed access with Free / PRO / ULTRA tiers:  
[mcpize.com](https://mcpize.com) → search `Spain Grants Intelligence MCP`

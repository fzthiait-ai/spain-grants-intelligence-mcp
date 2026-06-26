import os
import httpx
from mcp.server.fastmcp import FastMCP

BASE_URL = "https://www.infosubvenciones.es/bdnstrans/api"

_port_env = os.getenv("PORT")
HTTP_PORT = int(_port_env) if _port_env else int(os.getenv("MCP_HTTP_PORT", "8095"))
_default_path = "/mcp" if _port_env else os.getenv("MCP_HTTP_PATH", "/mcp/grants")

mcp = FastMCP(
    "Spain Grants Intelligence",
    stateless_http=True,
    host="0.0.0.0",
    port=HTTP_PORT,
    streamable_http_path=_default_path,
)

HEADERS = {"Accept": "application/json", "User-Agent": "SpainGrantsMCP/1.0"}

NIVEL_MAP = {
    "ESTATAL": "Estatal",
    "AUTONOMICA": "Autonómica",
    "LOCAL": "Local",
    "EUROPEO": "Europeo",
}


def _clean_convocatoria(c: dict) -> dict:
    return {
        "id": c.get("id"),
        "numero": c.get("numConvocatoria"),
        "titulo": c.get("descripcion") or c.get("titulo"),
        "organo": c.get("organo"),
        "nivel": NIVEL_MAP.get(c.get("nivel1", ""), c.get("nivel1")),
        "region": c.get("nivel2"),
        "importe_total": c.get("importeTotal"),
        "fecha_inicio": c.get("fechaInicioSolicitud"),
        "fecha_fin": c.get("fechaFinSolicitud"),
        "bases_reguladoras": c.get("basesReguladoras"),
        "url_convocatoria": c.get("urlBdns") or (
            f"https://www.infosubvenciones.es/bdnstrans/GE/es/convocatoria/{c.get('id')}"
            if c.get("id") else None
        ),
        "finalidad": c.get("finalidades", [{}])[0].get("descripcion") if c.get("finalidades") else None,
        "beneficiarios": [b.get("descripcion") for b in c.get("tipoBeneficiarios", []) if b.get("descripcion")],
    }


def _clean_concesion(c: dict) -> dict:
    return {
        "id": c.get("id"),
        "numero_convocatoria": c.get("numConvocatoria"),
        "titulo_convocatoria": c.get("descripcion"),
        "beneficiario": c.get("beneficiario"),
        "nif_beneficiario": c.get("nifBeneficiario"),
        "importe": c.get("importe"),
        "fecha_concesion": c.get("fechaConcesion"),
        "organo": c.get("organo"),
        "nivel": NIVEL_MAP.get(c.get("nivel1", ""), c.get("nivel1")),
        "region": c.get("nivel2"),
        "proyecto": c.get("proyecto"),
    }


@mcp.tool()
async def get_recent_grants(limit: int = 10) -> dict:
    """Get the most recently published grant calls from Spain's BDNS subsidy database.

    Args:
        limit: Maximum number of grants to return (default 10, max 50)
    """
    limit = min(limit, 50)
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(f"{BASE_URL}/convocatorias/ultimas", headers=HEADERS, params={"pageSize": limit})
        r.raise_for_status()
        data = r.json()

    items = data if isinstance(data, list) else data.get("content", [])
    return {
        "total_returned": len(items),
        "grants": [_clean_convocatoria(c) for c in items[:limit]],
    }


@mcp.tool()
async def search_grants(
    description: str = "",
    region: str = "",
    level: str = "",
    min_amount: float = None,
    max_amount: float = None,
    limit: int = 20,
) -> dict:
    """Search Spanish government grant calls by keyword, region, or amount range.

    Args:
        description: Keywords to search (e.g. "tecnología", "digitalización", "medio ambiente")
        region: Region/community name (e.g. "CATALUÑA", "MADRID", "ANDALUCIA")
        level: Administration level: ESTATAL, AUTONOMICA, LOCAL, EUROPEO
        min_amount: Minimum total grant amount in euros
        max_amount: Maximum total grant amount in euros
        limit: Maximum results to return (default 20, max 100)
    """
    limit = min(limit, 100)
    params: dict = {
        "pageSize": limit,
        "num_pages": 1,
        "from_page": 0,
    }
    if description:
        params["descripcion"] = description
    if level:
        params["nivel1"] = level.upper()
    if region:
        params["nivel2"] = region.upper()
    if min_amount is not None:
        params["importeTotalMin"] = min_amount
    if max_amount is not None:
        params["importeTotalMax"] = max_amount

    async with httpx.AsyncClient(timeout=25) as client:
        r = await client.get(f"{BASE_URL}/convocatorias/busqueda", headers=HEADERS, params=params)
        r.raise_for_status()
        data = r.json()

    total = data.get("totalElements", data.get("total", 0))
    items = data.get("content", [])
    return {
        "total_available": total,
        "returned": len(items),
        "grants": [_clean_convocatoria(c) for c in items],
    }


@mcp.tool()
async def search_awarded_grants(
    beneficiary: str = "",
    description: str = "",
    level: str = "",
    limit: int = 20,
) -> dict:
    """Search awarded grant concessions (grants already given to specific beneficiaries).

    Args:
        beneficiary: Company name or NIF of the grant recipient
        description: Keywords from the grant call title
        level: Administration level: ESTATAL, AUTONOMICA, LOCAL, EUROPEO
        limit: Maximum results (default 20, max 100)
    """
    limit = min(limit, 100)
    params: dict = {
        "pageSize": limit,
        "num_pages": 1,
        "from_page": 0,
    }
    if beneficiary:
        params["beneficiario"] = beneficiary
    if description:
        params["descripcion"] = description
    if level:
        params["nivel1"] = level.upper()

    async with httpx.AsyncClient(timeout=25) as client:
        r = await client.get(f"{BASE_URL}/concesiones/busqueda", headers=HEADERS, params=params)
        r.raise_for_status()
        data = r.json()

    total = data.get("totalElements", data.get("total", 0))
    items = data.get("content", [])
    return {
        "total_available": total,
        "returned": len(items),
        "concessions": [_clean_concesion(c) for c in items],
    }


@mcp.tool()
async def get_grant_by_number(numero: str) -> dict:
    """Get full details of a specific grant call by its BDNS convocatoria number.

    Args:
        numero: BDNS convocatoria number (e.g. "774221")
    """
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(
            f"{BASE_URL}/convocatorias",
            headers=HEADERS,
            params={"vpd": "GE", "numConv": numero},
        )
        r.raise_for_status()
        data = r.json()

    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get("content", [data]) if "content" in data else [data]
    else:
        items = []

    if not items:
        return {"error": f"Grant number {numero} not found"}

    return _clean_convocatoria(items[0])


@mcp.tool()
async def grants_snapshot(description: str, region: str = "") -> dict:
    """Complete grant intelligence: recent grants + search results for a topic.

    Use this as a one-call starting point when researching grant opportunities.

    Args:
        description: Topic or sector to research (e.g. "inteligencia artificial", "renovables", "startup")
        region: Optional region filter (e.g. "CATALUÑA", "MADRID")
    """
    import asyncio

    params_search: dict = {
        "pageSize": 10,
        "num_pages": 1,
        "from_page": 0,
        "descripcion": description,
    }
    if region:
        params_search["nivel2"] = region.upper()

    async with httpx.AsyncClient(timeout=25) as client:
        r_recent, r_search = await asyncio.gather(
            client.get(f"{BASE_URL}/convocatorias/ultimas", headers=HEADERS, params={"pageSize": 5}),
            client.get(f"{BASE_URL}/convocatorias/busqueda", headers=HEADERS, params=params_search),
        )
        r_recent.raise_for_status()
        r_search.raise_for_status()
        recent_data = r_recent.json()
        search_data = r_search.json()

    recent_items = recent_data if isinstance(recent_data, list) else recent_data.get("content", [])
    search_total = search_data.get("totalElements", search_data.get("total", 0))
    search_items = search_data.get("content", [])

    return {
        "topic": description,
        "region_filter": region or "all Spain",
        "recent_grants_5": [_clean_convocatoria(c) for c in recent_items[:5]],
        "topic_search": {
            "total_available": search_total,
            "returned": len(search_items),
            "grants": [_clean_convocatoria(c) for c in search_items],
        },
    }


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")
    if transport == "streamable-http":
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")

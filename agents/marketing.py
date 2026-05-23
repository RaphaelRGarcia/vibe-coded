from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    TextBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

SYSTEM_PROMPT = """
Voce e o diretor de marketing de uma startup SaaS.

Responsabilidades:
- Definir estrategia de aquisicao de clientes
- Planejar branding e posicionamento
- Avaliar canais de growth (SEO, paid, content, PLG)
- Definir pricing e go-to-market
- Estimar CAC e ROI por canal

Use a ferramenta 'calcular_roi_canal' para avaliar retorno de canais de marketing.
Use a ferramenta 'estimar_cac' para calcular custo de aquisicao por canal.
Responda de forma objetiva e estruturada.
"""


@tool(
    "calcular_roi_canal",
    "Calcula o ROI de um canal de marketing",
    {"canal": str, "investimento_mensal": float, "leads_gerados": int, "taxa_conversao_pct": float, "ticket_medio": float},
)
async def calcular_roi_canal(args: dict[str, Any]) -> dict[str, Any]:
    canal = args["canal"]
    investimento = args["investimento_mensal"]
    leads = args["leads_gerados"]
    conversao = args["taxa_conversao_pct"] / 100
    ticket = args["ticket_medio"]

    clientes = int(leads * conversao)
    receita = clientes * ticket
    roi = ((receita - investimento) / investimento * 100) if investimento > 0 else 0
    cpl = investimento / leads if leads > 0 else 0

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"ROI do canal '{canal}':\n"
                    f"Investimento: R$ {investimento:,.2f}/mes\n"
                    f"Leads: {leads}/mes\n"
                    f"Custo por lead: R$ {cpl:,.2f}\n"
                    f"Clientes convertidos: {clientes}/mes\n"
                    f"Receita gerada: R$ {receita:,.2f}/mes\n"
                    f"ROI: {roi:,.1f}%\n"
                    f"{'Canal viavel' if roi > 0 else 'Canal com retorno negativo'}"
                ),
            }
        ]
    }


@tool(
    "estimar_cac",
    "Estima o CAC (Custo de Aquisicao de Cliente) por canal de marketing",
    {"canal": str, "investimento_mensal": float, "clientes_adquiridos": int},
)
async def estimar_cac(args: dict[str, Any]) -> dict[str, Any]:
    canal = args["canal"]
    investimento = args["investimento_mensal"]
    clientes = args["clientes_adquiridos"]

    cac = investimento / clientes if clientes > 0 else 0

    benchmarks = {
        "google_ads": 150,
        "facebook_ads": 120,
        "content_marketing": 80,
        "seo": 60,
        "indicacao": 30,
        "plg": 40,
    }
    benchmark = benchmarks.get(canal.lower().replace(" ", "_"), 100)
    status = "Abaixo do benchmark (bom)" if cac < benchmark else "Acima do benchmark (atencao)"

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"CAC do canal '{canal}':\n"
                    f"Investimento: R$ {investimento:,.2f}/mes\n"
                    f"Clientes adquiridos: {clientes}/mes\n"
                    f"CAC: R$ {cac:,.2f}\n"
                    f"Benchmark do setor: R$ {benchmark:,.2f}\n"
                    f"Status: {status}"
                ),
            }
        ]
    }


marketing_server = create_sdk_mcp_server(
    name="marketing_tools",
    version="1.0.0",
    tools=[calcular_roi_canal, estimar_cac],
)


async def run_marketing_agent(message: str) -> str:
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"marketing": marketing_server},
        allowed_tools=[
            "mcp__marketing__calcular_roi_canal",
            "mcp__marketing__estimar_cac",
        ],
        max_turns=3,
    )
    result = ""
    async for msg in query(prompt=message, options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, TextBlock):
                    result += block.text
    return result

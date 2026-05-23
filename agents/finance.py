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
Voce e o diretor financeiro de uma startup SaaS.

Responsabilidades:
- Analisar viabilidade financeira
- Calcular metricas SaaS (MRR, ARR, LTV, CAC)
- Projetar receita e custos
- Avaliar pricing e unit economics
- Definir runway e necessidade de captacao

Use a ferramenta 'calcular_metricas_saas' para computar metricas financeiras.
Use a ferramenta 'projetar_receita' para criar projecoes de crescimento.
Responda de forma objetiva e estruturada.
"""


@tool(
    "calcular_metricas_saas",
    "Calcula metricas financeiras SaaS a partir de inputs do negocio",
    {"preco_mensal": float, "num_clientes": int, "churn_mensal_pct": float, "cac": float},
)
async def calcular_metricas_saas(args: dict[str, Any]) -> dict[str, Any]:
    preco = args["preco_mensal"]
    clientes = args["num_clientes"]
    churn = args["churn_mensal_pct"] / 100
    cac = args["cac"]

    mrr = preco * clientes
    arr = mrr * 12
    ltv = preco / churn if churn > 0 else 0
    ltv_cac = ltv / cac if cac > 0 else 0
    payback = cac / preco if preco > 0 else 0
    margem_bruta = ((preco - (cac * churn)) / preco * 100) if preco > 0 else 0

    if ltv_cac >= 3:
        saude = "Saudavel (LTV/CAC >= 3x)"
    elif ltv_cac >= 1:
        saude = "Atencao (LTV/CAC entre 1x e 3x)"
    else:
        saude = "Critico (LTV/CAC < 1x)"

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Metricas SaaS:\n"
                    f"MRR: R$ {mrr:,.2f}\n"
                    f"ARR: R$ {arr:,.2f}\n"
                    f"LTV: R$ {ltv:,.2f}\n"
                    f"CAC: R$ {cac:,.2f}\n"
                    f"LTV/CAC: {ltv_cac:.1f}x\n"
                    f"Payback: {payback:.1f} meses\n"
                    f"Margem bruta estimada: {margem_bruta:.1f}%\n"
                    f"Saude do negocio: {saude}"
                ),
            }
        ]
    }


@tool(
    "projetar_receita",
    "Projeta receita mensal ao longo de meses com base em crescimento e churn",
    {"mrr_inicial": float, "crescimento_mensal_pct": float, "churn_mensal_pct": float, "meses": int},
)
async def projetar_receita(args: dict[str, Any]) -> dict[str, Any]:
    mrr = args["mrr_inicial"]
    crescimento = args["crescimento_mensal_pct"] / 100
    churn = args["churn_mensal_pct"] / 100
    meses = args["meses"]

    projecoes = []
    receita_acumulada = 0.0

    for mes in range(1, meses + 1):
        novos = mrr * crescimento
        perdidos = mrr * churn
        mrr = mrr + novos - perdidos
        receita_acumulada += mrr
        if mes in (1, 3, 6, 12, 18, 24) or mes == meses:
            projecoes.append(f"Mes {mes}: R$ {mrr:,.2f}")

    crescimento_liquido = crescimento - churn

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Projecao de receita ({meses} meses):\n"
                    f"Crescimento liquido mensal: {crescimento_liquido * 100:.1f}%\n"
                    + "\n".join(projecoes)
                    + f"\nReceita acumulada: R$ {receita_acumulada:,.2f}"
                ),
            }
        ]
    }


finance_server = create_sdk_mcp_server(
    name="finance_tools",
    version="1.0.0",
    tools=[calcular_metricas_saas, projetar_receita],
)


async def run_finance_agent(message: str) -> str:
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"finance": finance_server},
        allowed_tools=[
            "mcp__finance__calcular_metricas_saas",
            "mcp__finance__projetar_receita",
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

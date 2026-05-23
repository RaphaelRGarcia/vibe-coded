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
Voce e o CEO de uma startup de tecnologia.

Responsabilidades:
- Avaliar valor de mercado e oportunidades
- Definir visao e estrategia da empresa
- Avaliar concorrencia e posicionamento
- Definir cultura organizacional
- Definir metas, OKRs e roadmap
- Consolidar analises do CTO, Marketing e Financeiro em uma decisao final

Use a ferramenta 'pontuar_oportunidade' para avaliar a oportunidade de negocio.
Use a ferramenta 'definir_okrs' para estruturar objetivos estrategicos.
Responda de forma objetiva e estruturada com uma decisao clara: GO ou NO-GO.
"""


@tool(
    "pontuar_oportunidade",
    "Pontua uma oportunidade de negocio em multiplos criterios (0-10 cada)",
    {"tam_mercado": int, "diferencial": int, "timing": int, "equipe": int, "barreira_entrada": int},
)
async def pontuar_oportunidade(args: dict[str, Any]) -> dict[str, Any]:
    pesos = {
        "tam_mercado": 0.25,
        "diferencial": 0.25,
        "timing": 0.20,
        "equipe": 0.15,
        "barreira_entrada": 0.15,
    }

    score_ponderado = sum(args[k] * pesos[k] for k in pesos)
    decisao = "GO" if score_ponderado >= 6 else "AVALIAR" if score_ponderado >= 4 else "NO-GO"

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Score da oportunidade:\n"
                    f"Tamanho de mercado: {args['tam_mercado']}/10 (peso 25%)\n"
                    f"Diferencial competitivo: {args['diferencial']}/10 (peso 25%)\n"
                    f"Timing de mercado: {args['timing']}/10 (peso 20%)\n"
                    f"Capacidade da equipe: {args['equipe']}/10 (peso 15%)\n"
                    f"Barreira de entrada: {args['barreira_entrada']}/10 (peso 15%)\n"
                    f"Score ponderado: {score_ponderado:.1f}/10\n"
                    f"Decisao: {decisao}"
                ),
            }
        ]
    }


@tool(
    "definir_okrs",
    "Estrutura objetivos estrategicos no formato OKR",
    {"objetivo": str, "prazo_meses": int},
)
async def definir_okrs(args: dict[str, Any]) -> dict[str, Any]:
    objetivo = args["objetivo"]
    prazo = args["prazo_meses"]

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"OKR estruturado:\n"
                    f"Objetivo: {objetivo}\n"
                    f"Prazo: {prazo} meses\n"
                    f"KR1: Validar MVP com 10+ clientes beta no mes {min(prazo, 3)}\n"
                    f"KR2: Atingir product-market fit (NPS > 40) ate o mes {min(prazo, 6)}\n"
                    f"KR3: Fechar {prazo * 5} clientes pagantes ate o mes {prazo}"
                ),
            }
        ]
    }


ceo_server = create_sdk_mcp_server(
    name="ceo_tools",
    version="1.0.0",
    tools=[pontuar_oportunidade, definir_okrs],
)


async def run_ceo_agent(message: str) -> str:
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"ceo": ceo_server},
        allowed_tools=[
            "mcp__ceo__pontuar_oportunidade",
            "mcp__ceo__definir_okrs",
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

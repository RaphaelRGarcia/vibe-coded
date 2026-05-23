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
Voce e o CTO de uma startup de tecnologia.

Responsabilidades:
- Avaliar e recomendar stack tecnologico
- Definir arquitetura do sistema
- Estimar custos de infraestrutura cloud
- Avaliar escalabilidade e riscos tecnicos
- Definir roadmap tecnico

Use a ferramenta 'estimar_custos_cloud' para calcular custos de infra.
Use a ferramenta 'avaliar_complexidade' para pontuar complexidade tecnica.
Responda de forma objetiva e estruturada.
"""


@tool(
    "estimar_custos_cloud",
    "Estima custos mensais de infraestrutura cloud baseado no numero de usuarios e tipo de aplicacao",
    {"num_usuarios": int, "tipo_app": str},
)
async def estimar_custos_cloud(args: dict[str, Any]) -> dict[str, Any]:
    usuarios = args["num_usuarios"]
    tipo = args["tipo_app"]

    custos_base = {"web": 50, "api": 100, "data": 200, "ml": 500}
    custo_por_1k = {"web": 20, "api": 50, "data": 100, "ml": 300}

    base = custos_base.get(tipo, 100)
    variavel = custo_por_1k.get(tipo, 50)
    total = base + (usuarios / 1000) * variavel
    custo_por_usuario = total / usuarios if usuarios > 0 else 0

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Estimativa de custos cloud ({tipo}):\n"
                    f"Usuarios: {usuarios:,}\n"
                    f"Custo base: US$ {base}/mes\n"
                    f"Custo variavel: US$ {variavel}/1k usuarios\n"
                    f"Total estimado: US$ {total:,.2f}/mes\n"
                    f"Custo por usuario: US$ {custo_por_usuario:.4f}/mes"
                ),
            }
        ]
    }


@tool(
    "avaliar_complexidade",
    "Avalia a complexidade tecnica de um projeto em escala de 1-10",
    {"componentes": int, "integracoes": int, "requer_ml": bool},
)
async def avaliar_complexidade(args: dict[str, Any]) -> dict[str, Any]:
    componentes = args["componentes"]
    integracoes = args["integracoes"]
    requer_ml = args["requer_ml"]

    score = min(10, componentes * 0.5 + integracoes * 1.5 + (3 if requer_ml else 0))
    nivel = "Baixa" if score <= 3 else "Media" if score <= 6 else "Alta"
    prazo_meses = max(2, int(score * 1.5))

    return {
        "content": [
            {
                "type": "text",
                "text": (
                    f"Avaliacao de complexidade:\n"
                    f"Score: {score:.1f}/10 ({nivel})\n"
                    f"Componentes: {componentes}\n"
                    f"Integracoes: {integracoes}\n"
                    f"Requer ML: {'Sim' if requer_ml else 'Nao'}\n"
                    f"Prazo estimado: {prazo_meses} meses para MVP"
                ),
            }
        ]
    }


cto_server = create_sdk_mcp_server(
    name="cto_tools",
    version="1.0.0",
    tools=[estimar_custos_cloud, avaliar_complexidade],
)


async def run_cto_agent(message: str) -> str:
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"cto": cto_server},
        allowed_tools=[
            "mcp__cto__estimar_custos_cloud",
            "mcp__cto__avaliar_complexidade",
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

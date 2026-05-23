import asyncio

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from orchestrator import run_company_simulation


console = Console()

IDEA = """
Queremos criar uma plataforma
de observabilidade Kubernetes
para pequenas empresas.
"""


async def main():
    console.print("\n[bold cyan]Mini Company AI - Simulacao de Startup[/bold cyan]\n")
    console.print(Panel(IDEA.strip(), title="Ideia", border_style="yellow"))

    roles_config = {
        "cto": ("CTO", "blue"),
        "marketing": ("Marketing", "green"),
        "financeiro": ("Financeiro", "yellow"),
        "ceo": ("CEO", "red"),
    }

    with console.status("[bold green]Analisando ideia com o time executivo..."):
        result = await run_company_simulation(IDEA)

    for key, (label, color) in roles_config.items():
        if key in result:
            console.print(
                Panel(
                    Markdown(result[key]),
                    title=f"[bold]{label}[/bold]",
                    border_style=color,
                )
            )


if __name__ == "__main__":
    asyncio.run(main())

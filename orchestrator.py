from agents.cto import run_cto_agent
from agents.marketing import run_marketing_agent
from agents.ceo import run_ceo_agent
from agents.finance import run_finance_agent


async def run_company_simulation(idea: str) -> dict[str, str]:

    cto_response = await run_cto_agent(idea)

    marketing_response = await run_marketing_agent(
        f"Ideia:\n{idea}\n\n"
        f"Consideracoes tecnicas do CTO:\n{cto_response}"
    )

    finance_response = await run_finance_agent(
        f"Ideia:\n{idea}\n\n"
        f"Consideracoes tecnicas do CTO:\n{cto_response}\n\n"
        f"Consideracoes de marketing:\n{marketing_response}"
    )

    ceo_response = await run_ceo_agent(
        f"Ideia:\n{idea}\n\n"
        f"Consideracoes tecnicas do CTO:\n{cto_response}\n\n"
        f"Consideracoes de marketing:\n{marketing_response}\n\n"
        f"Consideracoes financeiras:\n{finance_response}"
    )

    return {
        "cto": cto_response,
        "marketing": marketing_response,
        "financeiro": finance_response,
        "ceo": ceo_response,
    }

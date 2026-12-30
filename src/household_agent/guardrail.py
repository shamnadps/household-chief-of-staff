"""Budget enforcement. Deterministic — never delegated to model judgment.

The agent proposes an amount; this runs *after* it and *before* anything is
written or emailed. Over-budget proposals are never silently dropped — they are
flagged ``needs_override`` and still surfaced to the human.
"""

from __future__ import annotations

from typing import Literal

from household_agent.data import table as repo
from household_agent.models import Category

GuardrailResult = Literal["within_limit", "needs_override"]


def check_budget(category: Category, amount: float) -> GuardrailResult:
    budget = repo.get_budget(category)
    # Money waiting for a decision counts too, or several proposals could each
    # fit on their own and together break the limit.
    pending = sum(
        tx.amount
        for tx in repo.get_transactions()
        if tx.category == category and tx.status in ("proposed", "approved")
    )
    # rounded so float noise does not push an exact fit over the limit
    if round(budget.spent_this_period + pending + amount, 2) <= budget.monthly_limit:
        return "within_limit"
    return "needs_override"

"""Metrics repository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cursor_live_trainer.models import AppMetricsORM


class MetricsRepository:
    """Simple key-value metrics store."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def increment(self, key: str, amount: int = 1) -> int:
        result = await self._session.execute(
            select(AppMetricsORM).where(AppMetricsORM.key == key)
        )
        metric = result.scalar_one_or_none()
        if metric is None:
            metric = AppMetricsORM(key=key, value=amount)
            self._session.add(metric)
        else:
            metric.value += amount
        await self._session.commit()
        await self._session.refresh(metric)
        return metric.value

    async def get(self, key: str) -> int:
        result = await self._session.execute(
            select(AppMetricsORM).where(AppMetricsORM.key == key)
        )
        metric = result.scalar_one_or_none()
        return metric.value if metric else 0

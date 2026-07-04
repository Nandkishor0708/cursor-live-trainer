"""Initialize the SQLite database."""

import asyncio

from cursor_live_trainer.logging import setup_logging
from cursor_live_trainer.repositories import init_database


async def main() -> None:
    setup_logging()
    await init_database()
    print("Database initialized successfully.")


if __name__ == "__main__":
    asyncio.run(main())

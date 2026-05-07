"""Entry point with auto-restart supervisor.

Spawns the bot and restarts it with exponential backoff on any crash so the
process never dies silently.
"""

import asyncio
import logging
import sys

from bot_app.runner import run_bot
from bot_app.utils import setup_logging

logger = logging.getLogger("bot.supervisor")


async def supervisor() -> None:
    backoff = 1
    while True:
        try:
            await run_bot()
            logger.info("Bot exited cleanly; restarting in %ss", backoff)
        except asyncio.CancelledError:
            raise
        except KeyboardInterrupt:
            raise
        except Exception:
            logger.exception("Bot crashed; restarting in %ss", backoff)
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 60)


def main() -> None:
    setup_logging()
    try:
        asyncio.run(supervisor())
    except KeyboardInterrupt:
        logger.info("Shutting down (KeyboardInterrupt)")
        sys.exit(0)


if __name__ == "__main__":
    main()

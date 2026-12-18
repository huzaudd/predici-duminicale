import datetime
import logging
from pathlib import Path

from catholic_mass_readings import USCCB
from catholic_mass_readings.challenge import BrowserConfig, ChallengeError

from .exceptions import ReadingsUnavailableError

logger = logging.getLogger(__name__)


class ReadingsFetcher:
    def __init__(self, cookie_cache: Path, timeout: int = 90, headless: bool = False):
        self._config = BrowserConfig(
            headless=headless,
            timeout=timeout,
            cookie_cache=str(cookie_cache),
        )

    async def fetch(self, date: datetime.date) -> str:
        logger.info("Caut lecturile pentru %s", date)
        try:
            async with USCCB(self._config) as usccb:
                mass = await usccb.get_mass_from_date(date)
                if mass is None:
                    raise ReadingsUnavailableError(f"Mass None pentru {date}")
                result = str(mass)
                logger.info("Lecturi extrase (%d caractere)", len(result))
                return result
        except ChallengeError as e:
            logger.error("JavaScript challenge: %r", e)
            raise ReadingsUnavailableError(str(e)) from e
        except ReadingsUnavailableError:
            raise
        except Exception as e:
            logger.exception("Eroare neașteptată la descărcare")
            raise ReadingsUnavailableError(str(e)) from e
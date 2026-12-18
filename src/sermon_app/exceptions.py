class QuotaExceededError(Exception):
    """Cota Gemini API a fost depășită (429)."""


class ReadingsUnavailableError(Exception):
    """Nu s-au putut obține lecturile."""


class SermonGenerationError(Exception):
    """Eroare la generarea predicii."""
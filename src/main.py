import logging

from sermon_app.config import Settings
from sermon_app.pipeline import SermonPipeline


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    settings = Settings.load()
    SermonPipeline(settings).run()


if __name__ == "__main__":
    main()
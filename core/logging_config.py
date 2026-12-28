import logging
from pathlib import Path


def configure_logging(log_path="gestore_esami.log"):
    logging.basicConfig(
        filename=Path(log_path),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )
    return logging.getLogger("gestore_esami")


def log_callback_exception(logger, exc_type, exc_value, traceback):
    logger.error(
        "Errore non gestito nell'interfaccia",
        exc_info=(exc_type, exc_value, traceback),
    )

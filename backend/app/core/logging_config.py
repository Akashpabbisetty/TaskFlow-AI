import logging


def setup_logging(level: int = logging.INFO) -> None:
    """Configures the root logger once, at startup. Without this, loggers
    created with logging.getLogger(__name__) elsewhere in the app (e.g. the
    request-logging middleware) are wired up correctly but silently produce
    no output, because Python's root logger defaults to WARNING with no
    handler attached.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # pymongo/motor log every heartbeat and topology change at DEBUG, which
    # drowns out the app's own logs. Cap them regardless of app log level.
    for noisy_logger in ("pymongo", "motor"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)

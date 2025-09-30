import logging
import structlog

def setup_logging():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.stdlib.add_log_level,
            structlog.processors.JSONRenderer(),
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
            # structlog.dev.ConsoleRenderer(),  # Читаемый вывод
        ],
        logger_factory=structlog.stdlib.LoggerFactory()
    )

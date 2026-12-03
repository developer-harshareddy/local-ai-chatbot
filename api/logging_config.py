
import logging


def configure_logging(app_settings):
    """
    Configure application-wide logging based on environment.
    """

    log_level = (
        logging.DEBUG
        if app_settings.debug
        else logging.INFO
    )

    logging.basicConfig(
        level=log_level,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Update the root logger even if handlers already exist.
    logging.getLogger().setLevel(log_level)

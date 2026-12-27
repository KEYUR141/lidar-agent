import logging

from lidar_agent.logging_config import configure_logging


def main() -> None:
    configure_logging()
    logging.getLogger("fastapi").info("lidar-agent starting")


if __name__ == "__main__":
    main()

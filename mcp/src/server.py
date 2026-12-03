"""Startup file: Claude Desktop runs this with the settings from the install screen."""

import os

from consigaa.app import build_server

if __name__ == "__main__":
    build_server(os.environ.get("SIGAA_USERNAME", ""), os.environ.get("SIGAA_PASSWORD", "")).run()

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text

console = Console()

CONFIG_DIR = Path.home() / ".config" / "codexbd_ai"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"

NEURAL_ART = """


⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣾⣿⣿⣿⣿⣿⣿⣿⣷⣦⣀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣶⣶⣶⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣀⣀⣠⣾⣿⣿⡿⠟⢉⣉⣉⣉⠛⠿⣿⣿⣿⣷⡀⠀⠀⠀⠀⠀⣼⣿⣿⣿⣿⣿⣿⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⣾⣿⣿⣿⣿⣿⣿⡿⢋⣴⣾⣿⣿⣿⣿⣿⣶⣄⠹⣿⣿⣿⡀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣾⣿⣿⡿⠟⢋⣉⣉⣉⡉⢁⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣇⠸⣿⣿⣷⠀⠀⠀⠀⠻⣿⣿⣿⣿⣿⣿⣿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣰⣿⣿⡿⠋⣠⣾⣿⣿⣿⣿⣿⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠉⠛⠛⢻⣿⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⣤⣤⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣿⣿⣿⠃⣼⣿⣿⣿⣿⣿⣿⣿⠈⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠈⢿⣿⣿⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣾⣿⣿⣿⣿⣿⣿⣦⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⢀⣼⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣧⡌⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣿⣿⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢀⣴⣿⣿⣿⠿⠃⣈⣉⣉⣉⠛⠿⣿⣿⣿⣿⣿⣷⣤⣈⠹⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣧⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⠁⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢰⣿⣿⣿⠏⣡⣶⣿⣿⣿⣿⣿⣿⣶⣄⣹⣿⣿⣿⣿⣿⣿⣦⠘⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⣿⣿⣇⠀⠀⠀⠀⠀⠀⣠⣾⣿⣿⡿⣿⣿⣿⠿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⢰⣿⣿⣿⠁⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⣿⣿⠀⠻⠿⠿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠻⠟⠿⠆⠀⠀⠀⠀⠾⠿⠿⠟⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⢸⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠏⣰⣿⣿⣿⣿⡿⠀⣰⣶⣶⣶⣶⣶⣶⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣶⣶⣶⣶⣶⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⢸⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⡏⢹⣿⣿⣿⣿⣿⣟⣉⣠⣶⣿⣿⣿⣿⣿⠃⣸⣿⣿⣿⣿⣿⣿⣿⣷⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⢠⣾⣿⣿⣿⠀⢿⣿⣿⣿⣿⣿⣿⣿⣷⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇⢰⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⣴⣿⣿⡿⠋⣠⣤⣄⠻⣿⣿⣿⣿⣿⣿⣿⣦⠘⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇⢠⣿⣿⣿⣿⣿⡿⣿⣿⣿⣿⣿⣧⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⣼⣿⣿⠏⢠⣾⣿⣿⣿⣷⣤⣉⡉⢻⣿⣿⣿⣿⣷⣄⠙⢿⣿⣿⣿⣿⣿⣿⣿⡟⠀⣾⣿⣿⣿⣿⣿⠁⢻⣿⣿⣿⣿⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣤⣤⣤⣄⡀⠀⠀
⢰⣿⣿⡏⢠⣿⣿⣿⣿⣿⣿⣿⣿⣿⣆⠹⢿⣿⣿⣿⣿⠷⢀⣈⣉⠙⠛⠛⠛⠋⠀⣾⣿⣿⣿⣿⣿⠃⠀⠀⢿⣿⣿⣿⣿⣿⣆⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⣰⣿⣿⣿⣿⣿⣿⣿⣦⠀
⣿⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣤⣄⣀⣠⣤⣴⣿⣿⣿⣿⣿⣿⡿⠀⣴⣿⣿⣿⣿⣿⠏⠀⠀⠀⠀⢿⣿⣿⣿⣿⣿⡄⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡄
⢿⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠁⣰⣿⣿⣿⣿⣿⣿⣤⣤⣤⣤⣤⣬⣿⣿⣿⣿⣿⣿⡀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠘⠛⠛⠛⠛⠛⠛⠻⣿⣿⣿⣿⣿⣿⣿⡿⠀
⠘⣿⣿⣷⡈⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠿⠛⠛⠻⠿⣿⣿⣿⣿⣿⠃⣠⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠉⠻⠿⢿⠿⠿⠋⠀⠀
⠀⠹⣿⣿⣷⡄⠹⢿⣿⣿⣿⣿⣿⡿⠋⣁⣴⣶⣶⣶⣶⣶⣾⣿⣿⣿⠏⢠⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⣿⣿⣿⠇⣠⣤⡉⠛⠻⠿⠟⢡⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡏⢀⣾⣿⣿⣿⣿⣿⠇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⣿⣿⣿⣿⣿⣧⠀⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⢸⣿⣿⡏⢰⣿⣿⣿⣿⣶⣦⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡟⢀⣼⣿⣿⣿⣿⣿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢿⣿⣿⣿⣿⣿⡇⠀⠀⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⢸⣿⣿⣇⠸⣿⣿⣿⣿⣿⣿⣠⣿⣿⣿⣿⢿⣿⣿⣿⣿⣿⡟⠁⠸⠿⠿⠿⠿⠿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠿⠿⠿⠿⠿⠿⠀⠀⠻⠿⠿⠿⠿⠿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⣿⣿⣿⡆⠹⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⢻⣿⣿⣿⣿⣷⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⠀⣴⣶⣶⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣶⣶⠀⠀⠀⠀⠰⣶⣶⣶⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠘⢿⣿⣿⣦⡈⠻⢿⣿⣿⣿⣿⣿⣿⣿⣧⠈⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣼⣿⣿⡏⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣦⣴⣶⣦⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠈⠻⣿⣿⣿⡇⢸⣿⣿⣿⣿⣿⣿⣿⣿⠟⢀⣈⣉⡙⠛⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣰⣿⣿⡟⠀⠀⠀⠀⠀⠀⠀⠀⠈⢻⣿⣿⣿⣿⣿⣿⣿⣧⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢸⣿⣿⣇⢸⣿⣿⣿⣿⣿⣿⣿⠏⢠⣿⣿⣿⣿⣿⣶⡈⢻⣿⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣿⣿⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠘⣿⣿⣿⣄⠻⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⣿⣿⣿⣿⣿⡀⢹⣿⣿⣿⣿⣿⣿⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⣾⣿⣿⠇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣿⣿⣿⣿⣿⡿⠁⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠘⢿⣿⣿⣦⣌⠛⠿⠿⠿⠿⠀⣿⣿⣿⣿⣿⣿⣿⣿⣷⣾⣿⣿⣿⣿⣿⡟⠀⣿⣿⣿⠀⠀⠀⠀⠀⠀⣠⣤⣼⣿⣿⡟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⠿⠿⠿⠿⠛⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠈⠻⢿⣿⣿⣿⣶⣶⣶⣶⣆⠹⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠃⣸⣿⣿⡟⠀⠀⠀⠀⣰⣿⣿⣿⣿⣿⣿⣷⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠛⠻⠿⣿⣿⣿⣿⣦⠙⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠟⢃⣼⣿⣿⡟⠀⠀⠀⠀⠀⣿⣿⣿⣿⣿⣿⣿⣿⣷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢻⣿⣿⣿⣤⡉⠛⠿⢿⣿⣿⡿⠿⠓⣁⣴⣿⣿⣿⠟⠀⠀⠀⠀⠀⠀⢿⣿⣿⣿⣿⣿⣿⣿⡟⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⣿⣿⣿⣿⣶⣦⣤⣤⣴⣶⣿⣿⣿⡿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠛⠿⠿⢿⣿⣿⣿⠿⠿⠛⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀\



"""

BANNER_ART = """\
 ██████╗ ██████╗ ██████╗ ███████╗██╗  ██╗    ██████╗ ██████╗
██╔════╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝    ██╔══██╗██╔══██╗
██║     ██║   ██║██║  ██║█████╗   ╚███╔╝     ██████╔╝██║  ██║
██║     ██║   ██║██║  ██║██╔══╝   ██╔██╗     ██╔══██╗██║  ██║
╚██████╗╚██████╔╝██████╔╝███████╗██╔╝ ██╗    ██████╔╝██████╔╝
 ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝    ╚═════╝ ╚═════╝\
"""


def clear_screen_full() -> None:
    sys.stdout.write("\033[3J\033[H\033[2J")
    sys.stdout.flush()
    console.clear()


def load_saved_config() -> Dict[str, str]:
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {str(k): str(v) for k, v in data.items() if v}
        except Exception:
            pass
    return {}


def save_config(data: Dict[str, str]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def resolve_settings() -> Dict[str, str]:
    saved = load_saved_config()
    api_key = (
        os.environ.get("AGENT_API_KEY")
        or os.environ.get("GROQ_API_KEY")
        or saved.get("api_key", "")
    ).strip()
    base_url = (
        os.environ.get("AGENT_BASE_URL")
        or saved.get("base_url")
        or DEFAULT_BASE_URL
    ).strip()
    model = (
        os.environ.get("AGENT_MODEL")
        or saved.get("model")
        or DEFAULT_MODEL
    ).strip()
    return {
        "api_key": api_key,
        "base_url": base_url,
        "model": model,
    }


def get_git_branch() -> str:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if res.returncode == 0:
            branch = res.stdout.strip()
            if branch and branch != "HEAD":
                return branch
    except Exception:
        pass
    return ""


def get_prompt_text() -> str:
    branch = get_git_branch()
    if branch:
        return (
            f"[bold bright_cyan]┌──([/bold bright_cyan]"
            f"[bold bright_green]CodeXBD[/bold bright_green]"
            f"[bold bright_cyan])-[/bold bright_cyan]"
            f"[bold bright_yellow][{branch}][/bold bright_yellow]\n"
            f"[bold bright_cyan]╰─❯[/bold bright_cyan] "
        )
    return (
        f"[bold bright_cyan]┌──([/bold bright_cyan]"
        f"[bold bright_green]CodeXBD[/bold bright_green]"
        f"[bold bright_cyan])[/bold bright_cyan]\n"
        f"[bold bright_cyan]╰─❯[/bold bright_cyan] "
    )


def run_setup_wizard(current: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    cur = current or resolve_settings()
    clear_screen_full()
    console.print(Text(NEURAL_ART, style="bold bright_cyan"), justify="center")
    console.print(Text(BANNER_ART, style="bold bright_green"), justify="center")

    info = (
        "[bold bright_cyan]TERMUX API KEY CONFIGURATION[/bold bright_cyan]\n"
        "Enter your API key (e.g. Groq gsk_...) directly in Termux.\n"
        f"Saved locally at: [bright_green]{CONFIG_FILE}[/bright_green]"
    )
    console.print(Panel(info, border_style="bright_cyan", box=box.SQUARE))

    api_key = Prompt.ask(
        "[bold bright_green]API Key[/bold bright_green]",
        default=cur.get("api_key", ""),
        show_default=False,
    ).strip()

    base_url = Prompt.ask(
        "[bold bright_cyan]Base URL[/bold bright_cyan]",
        default=cur.get("base_url") or DEFAULT_BASE_URL,
    ).strip()

    model = Prompt.ask(
        "[bold bright_cyan]Model[/bold bright_cyan]",
        default=cur.get("model") or DEFAULT_MODEL,
    ).strip()

    cfg = {
        "api_key": api_key,
        "base_url": base_url or DEFAULT_BASE_URL,
        "model": model or DEFAULT_MODEL,
    }
    save_config(cfg)
    os.environ["AGENT_API_KEY"] = cfg["api_key"]
    os.environ["AGENT_BASE_URL"] = cfg["base_url"]
    os.environ["AGENT_MODEL"] = cfg["model"]

    console.print("[bold bright_green]API key and configuration saved.[/bold bright_green]")
    return cfg


def render_portal(cfg: Dict[str, str]) -> None:
    clear_screen_full()
    console.print(Text(NEURAL_ART, style="bold bright_cyan"), justify="center")
    console.print(Text(BANNER_ART, style="bold bright_green"), justify="center")

    api_status = (
        "[bold bright_green]CONFIGURED[/bold bright_green]"
        if cfg.get("api_key")
        else "[bold bright_red]MISSING[/bold bright_red]"
    )
    now_str = datetime.now().strftime("%H:%M")

    meta_table = Table(
        show_header=False,
        box=None,
        padding=(0, 2),
        expand=True,
    )
    meta_table.add_column(style="bold bright_cyan", no_wrap=True)
    meta_table.add_column(style="bright_white")
    meta_table.add_column(style="bold bright_cyan", no_wrap=True)
    meta_table.add_column(style="bright_white")

    meta_table.add_row(
        "BRAND:",
        "[bold bright_green]CodeXBD[/bold bright_green]",
        "DEV:",
        "[bold bright_white]Khokon Talukdar[/bold bright_white]",
    )
    meta_table.add_row(
        "MODEL:",
        f"[bright_yellow]{cfg.get('model', DEFAULT_MODEL)}[/bright_yellow]",
        "API:",
        api_status,
    )
    meta_table.add_row(
        "CMDS:",
        "[bright_cyan]/key  /model  /setup  /clear  exit[/bright_cyan]",
        "TIME:",
        f"[bright_green]{now_str}[/bright_green]",
    )

    console.print(Panel(meta_table, border_style="bright_green", box=box.SQUARE))

    branch = get_git_branch() or "none"
    cwd_path = os.getcwd()
    shell_box = (
        "[bold bright_cyan]CODEX BD // CYBER SHELL[/bold bright_cyan]\n"
        f"├── [bold bright_green][CodeXBD][/bold bright_green] branch: [bold bright_yellow]({branch})[/bold bright_yellow]\n"
        f"├── [bold bright_cyan]STATUS:[/bold bright_cyan] [bold bright_green]ONLINE[/bold bright_green] | [bold bright_cyan]MODE:[/bold bright_cyan] [bold bright_yellow]AUTONOMOUS[/bold bright_yellow]\n"
        f"├── [bold bright_cyan]WORKON:[/bold bright_cyan] {cwd_path}\n"
        "└── [dim]Fresh session initialized. Ready for commands.[/dim]"
    )
    console.print(Panel(shell_box, border_style="bright_cyan", box=box.SQUARE))


def chat_completion(cfg: Dict[str, str], messages: List[Dict[str, str]]) -> str:
    if not cfg.get("api_key"):
        return "Error: API key is not set. Use /key YOUR_API_KEY or /setup."

    headers = {
        "Authorization": f"Bearer {cfg['api_key']}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": cfg.get("model") or DEFAULT_MODEL,
        "messages": messages,
        "temperature": 0.7,
    }

    resp = requests.post(
        cfg.get("base_url") or DEFAULT_BASE_URL,
        headers=headers,
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def main() -> None:
    cfg = resolve_settings()
    if not cfg.get("api_key"):
        cfg = run_setup_wizard(cfg)

    render_portal(cfg)

    messages: List[Dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are CodeXBD AI, a helpful CLI coding and automation assistant "
                "running in Android Termux. Keep responses clear, practical, and concise."
            ),
        }
    ]

    while True:
        try:
            user_input = Prompt.ask(get_prompt_text()).strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold bright_cyan]Exiting CodeXBD...[/bold bright_cyan]")
            break

        if not user_input:
            continue

        lower = user_input.lower()
        if lower in {"exit", "quit", "/exit"}:
            console.print("[bold bright_cyan]Exiting CodeXBD...[/bold bright_cyan]")
            break

        if lower == "/clear":
            messages = messages[:1]
            render_portal(cfg)
            continue

        if lower == "/setup":
            cfg = run_setup_wizard(cfg)
            render_portal(cfg)
            continue

        if user_input.startswith("/key "):
            new_key = user_input[5:].strip()
            if new_key:
                cfg["api_key"] = new_key
                save_config(cfg)
                os.environ["AGENT_API_KEY"] = new_key
                console.print("[bold bright_green]API key updated.[/bold bright_green]")
            else:
                console.print("[bold bright_red]Usage: /key YOUR_API_KEY[/bold bright_red]")
            continue

        if user_input.startswith("/model "):
            new_model = user_input[7:].strip()
            if new_model:
                cfg["model"] = new_model
                save_config(cfg)
                os.environ["AGENT_MODEL"] = new_model
                console.print(f"[bold bright_green]Model set to {new_model}[/bold bright_green]")
            else:
                console.print("[bold bright_red]Usage: /model <model_name>[/bold bright_red]")
            continue

        messages.append({"role": "user", "content": user_input})
        try:
            with console.status("[bold bright_cyan]Thinking...[/bold bright_cyan]"):
                reply = chat_completion(cfg, messages)
            messages.append({"role": "assistant", "content": reply})
            console.print(
                Panel(reply, title="[bold bright_green]CodeXBD[/bold bright_green]", border_style="bright_green")
            )
        except Exception as exc:
            messages.pop()
            console.print(f"[bold bright_red]Error:[/bold bright_red] {exc}")


if __name__ == "__main__":
    main()

"""Terminal colors for the chat shell. Color changes how text looks and never what it says."""

import ctypes
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

_STD_OUTPUT = -11
_VIRTUAL_TERMINAL = 0x0004
_RESET = "\033[0m"
_BOLD_CYAN = "\033[1;36m"
_BOLD_GREEN = "\033[1;32m"
_BOLD = "\033[1m"
_DIM = "\033[2m"
_YELLOW = "\033[33m"
_RED = "\033[31m"
_HEADING = re.compile(r"^#{1,6} .*$", re.MULTILINE)
_LABEL = re.compile(r"\*\*[^*\n]+\*\*")
_EVIDENCE = re.compile(r"\[E\d+\]")


def use_color(stream: Any, env: Mapping[str, str]) -> bool:
    """Color only a real terminal, and respect the NO_COLOR convention."""
    return stream.isatty() and "NO_COLOR" not in env and env.get("TERM") != "dumb"


def enable_windows_color() -> None:
    """Make the Windows console read color codes. Other systems already do."""
    if os.name != "nt":
        return
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(_STD_OUTPUT)
    mode = ctypes.c_ulong()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | _VIRTUAL_TERMINAL)


@dataclass(frozen=True)
class Theme:
    """Paints each kind of chat text. With enabled off, every method returns its text unchanged."""
    enabled: bool = False

    def _paint(self, code: str, text: str) -> str:
        return f"{code}{text}{_RESET}" if self.enabled else text

    def prompt(self, text: str) -> str:
        """Color the input prompt, keeping its line breaks outside the color."""
        return text.replace("you>", self._paint(_BOLD_GREEN, "you>"))

    def note(self, text: str) -> str:
        """Color status lines, such as a rewritten question."""
        return self._paint(_DIM, text)

    def error(self, text: str) -> str:
        """Color a failed turn."""
        return self._paint(_RED, text)

    def answer(self, text: str) -> str:
        """Color headings, bold labels, and evidence references in an answer."""
        if not self.enabled:
            return text
        text = _LABEL.sub(lambda match: self._paint(_BOLD, match.group(0)), text)
        text = _EVIDENCE.sub(lambda match: self._paint(_YELLOW, match.group(0)), text)
        return _HEADING.sub(lambda match: self._paint(_BOLD_CYAN, _strip(match.group(0))), text)


def _strip(text: str) -> str:
    """Remove codes from a heading, so its whole line keeps one color."""
    return re.sub(r"\033\[[\d;]*m", "", text)

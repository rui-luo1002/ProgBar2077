"""A dependency-free terminal progress bar for simulated uploads.

Use ProgBar as a context manager for an initial frame and cleanup on early
exit. Call it with the absolute number of units uploaded and an optional
footer string. By default, output goes to stderr. Redirected output receives
one status line with the configured padding.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import unicodedata
from fractions import Fraction
from operator import index
from time import monotonic, sleep
from types import TracebackType
from typing import (
    Literal,
    SupportsIndex,
    TextIO,
)


# CSS Color Level 3 extended color keywords.
# https://www.w3.org/TR/css-color-3/#svg-color
_CSS_COLORS: dict[str, str] = {
    "aliceblue": "#f0f8ff",
    "antiquewhite": "#faebd7",
    "aqua": "#00ffff",
    "aquamarine": "#7fffd4",
    "azure": "#f0ffff",
    "beige": "#f5f5dc",
    "bisque": "#ffe4c4",
    "black": "#000000",
    "blanchedalmond": "#ffebcd",
    "blue": "#0000ff",
    "blueviolet": "#8a2be2",
    "brown": "#a52a2a",
    "burlywood": "#deb887",
    "cadetblue": "#5f9ea0",
    "chartreuse": "#7fff00",
    "chocolate": "#d2691e",
    "coral": "#ff7f50",
    "cornflowerblue": "#6495ed",
    "cornsilk": "#fff8dc",
    "crimson": "#dc143c",
    "cyan": "#00ffff",
    "darkblue": "#00008b",
    "darkcyan": "#008b8b",
    "darkgoldenrod": "#b8860b",
    "darkgray": "#a9a9a9",
    "darkgreen": "#006400",
    "darkgrey": "#a9a9a9",
    "darkkhaki": "#bdb76b",
    "darkmagenta": "#8b008b",
    "darkolivegreen": "#556b2f",
    "darkorange": "#ff8c00",
    "darkorchid": "#9932cc",
    "darkred": "#8b0000",
    "darksalmon": "#e9967a",
    "darkseagreen": "#8fbc8f",
    "darkslateblue": "#483d8b",
    "darkslategray": "#2f4f4f",
    "darkslategrey": "#2f4f4f",
    "darkturquoise": "#00ced1",
    "darkviolet": "#9400d3",
    "deeppink": "#ff1493",
    "deepskyblue": "#00bfff",
    "dimgray": "#696969",
    "dimgrey": "#696969",
    "dodgerblue": "#1e90ff",
    "firebrick": "#b22222",
    "floralwhite": "#fffaf0",
    "forestgreen": "#228b22",
    "fuchsia": "#ff00ff",
    "gainsboro": "#dcdcdc",
    "ghostwhite": "#f8f8ff",
    "gold": "#ffd700",
    "goldenrod": "#daa520",
    "gray": "#808080",
    "green": "#008000",
    "greenyellow": "#adff2f",
    "grey": "#808080",
    "honeydew": "#f0fff0",
    "hotpink": "#ff69b4",
    "indianred": "#cd5c5c",
    "indigo": "#4b0082",
    "ivory": "#fffff0",
    "khaki": "#f0e68c",
    "lavender": "#e6e6fa",
    "lavenderblush": "#fff0f5",
    "lawngreen": "#7cfc00",
    "lemonchiffon": "#fffacd",
    "lightblue": "#add8e6",
    "lightcoral": "#f08080",
    "lightcyan": "#e0ffff",
    "lightgoldenrodyellow": "#fafad2",
    "lightgray": "#d3d3d3",
    "lightgreen": "#90ee90",
    "lightgrey": "#d3d3d3",
    "lightpink": "#ffb6c1",
    "lightsalmon": "#ffa07a",
    "lightseagreen": "#20b2aa",
    "lightskyblue": "#87cefa",
    "lightslategray": "#778899",
    "lightslategrey": "#778899",
    "lightsteelblue": "#b0c4de",
    "lightyellow": "#ffffe0",
    "lime": "#00ff00",
    "limegreen": "#32cd32",
    "linen": "#faf0e6",
    "magenta": "#ff00ff",
    "maroon": "#800000",
    "mediumaquamarine": "#66cdaa",
    "mediumblue": "#0000cd",
    "mediumorchid": "#ba55d3",
    "mediumpurple": "#9370db",
    "mediumseagreen": "#3cb371",
    "mediumslateblue": "#7b68ee",
    "mediumspringgreen": "#00fa9a",
    "mediumturquoise": "#48d1cc",
    "mediumvioletred": "#c71585",
    "midnightblue": "#191970",
    "mintcream": "#f5fffa",
    "mistyrose": "#ffe4e1",
    "moccasin": "#ffe4b5",
    "navajowhite": "#ffdead",
    "navy": "#000080",
    "oldlace": "#fdf5e6",
    "olive": "#808000",
    "olivedrab": "#6b8e23",
    "orange": "#ffa500",
    "orangered": "#ff4500",
    "orchid": "#da70d6",
    "palegoldenrod": "#eee8aa",
    "palegreen": "#98fb98",
    "paleturquoise": "#afeeee",
    "palevioletred": "#db7093",
    "papayawhip": "#ffefd5",
    "peachpuff": "#ffdab9",
    "peru": "#cd853f",
    "pink": "#ffc0cb",
    "plum": "#dda0dd",
    "powderblue": "#b0e0e6",
    "purple": "#800080",
    "red": "#ff0000",
    "rosybrown": "#bc8f8f",
    "royalblue": "#4169e1",
    "saddlebrown": "#8b4513",
    "salmon": "#fa8072",
    "sandybrown": "#f4a460",
    "seagreen": "#2e8b57",
    "seashell": "#fff5ee",
    "sienna": "#a0522d",
    "silver": "#c0c0c0",
    "skyblue": "#87ceeb",
    "slateblue": "#6a5acd",
    "slategray": "#708090",
    "slategrey": "#708090",
    "snow": "#fffafa",
    "springgreen": "#00ff7f",
    "steelblue": "#4682b4",
    "tan": "#d2b48c",
    "teal": "#008080",
    "thistle": "#d8bfd8",
    "tomato": "#ff6347",
    "turquoise": "#40e0d0",
    "violet": "#ee82ee",
    "wheat": "#f5deb3",
    "white": "#ffffff",
    "whitesmoke": "#f5f5f5",
    "yellow": "#ffff00",
    "yellowgreen": "#9acd32",
}
_MIN_PANEL_COLUMNS = 24
_MAX_PANEL_COLUMNS = 69


def _accent_code(color: str) -> str:
    """Convert a CSS color name or hex value to an ANSI foreground code.

    Args:
        color: A CSS3 color name or a three- or six-digit hex color.

    Returns:
        ANSI foreground parameters without the escape sequence.

    Raises:
        ValueError: The color name or hex code is unsupported.
    """
    value = color.strip().lower()
    if not value.startswith("#"):
        name = re.sub(r"[\s_-]+", "", value)
        value = _CSS_COLORS.get(name, "")
    if re.fullmatch(r"#[0-9a-f]{3}", value):
        value = "#" + "".join(digit * 2 for digit in value[1:])
    if not re.fullmatch(r"#[0-9a-f]{6}", value):
        raise ValueError("color must be a CSS3 name, #RGB, or #RRGGBB")
    red, green, blue = (int(value[start:start + 2], 16) for start in (1, 3, 5))
    return f"38;2;{red};{green};{blue}"


def _single_line(text: str, encoding: str) -> str:
    """Replace control characters and fit text to the stream encoding."""
    printable = "".join(char if char.isprintable() else " " for char in text)
    return printable.encode(encoding, "replace").decode(encoding)


def _clip(text: str, columns: int | None = None) -> tuple[str, int]:
    """Measure text in terminal columns and optionally clip it.

    Args:
        text: The text to fit.
        columns: The maximum display width, if any.

    Returns:
        The fitting prefix and its width in terminal columns.
    """
    width = 0
    for offset, char in enumerate(text):
        char_width = 1
        if unicodedata.category(char) in ("Mn", "Me"):
            char_width = 0
        elif unicodedata.east_asian_width(char) in ("W", "F"):
            char_width = 2
        if columns is not None and width + char_width > columns:
            return text[:offset], width
        width += char_width
    return text, width


def _icon_rows(icon: str | list[str] | list[list[str]] | None, encoding: str) -> tuple[tuple[str, ...], int]:
    """Fit text artwork into the three rows beside the panel.

    Args:
        icon: A line of text, up to three rows of text, or None.
        encoding: The encoding of the output stream.

    Returns:
        The padded icon rows and their display width. An empty icon has
        no rows and a width of zero.

    Raises:
        ValueError: The icon has too many rows or contains nonprintable text.
    """
    if icon is None:
        return (), 0
    if isinstance(icon, str):
        rows = (icon,)
    else:
        matrix = icon
        try:
            rows = tuple("".join(row) for row in matrix)
        except TypeError:
            raise ValueError("icon rows must contain text") from None
    if len(rows) > 3 or any(row and not row.isprintable() for row in rows):
        raise ValueError("icon must contain at most three rows of printable text")

    above = (3 - len(rows)) // 2
    rows = ("",) * above + rows + ("",) * (3 - len(rows) - above)
    encoded = [row.encode(encoding, "replace").decode(encoding) for row in rows]
    widths = [_clip(row)[1] for row in encoded]
    width = max(widths)
    if not width:
        return (), 0
    return tuple(row + " " * (width - used) for row, used in zip(encoded, widths)), width


class ProgBar:
    """A terminal upload panel with a progress meter and elapsed time.

    Timing starts on the first update and stops when the upload ends.
    When the upload ends, the title briefly goes blank, then shows its result.

    Attributes:
        total: The number of units required to finish the upload.
        completed: The number of units uploaded so far.
        event_name: The event title displayed while the upload is active.
    """

    def __init__(
        self,
        name: str = "Processing",
        total: SupportsIndex | float = 1.0,
        *,
        color: str = "indianred",
        icon: str | list[str] | list[list[str]] | None = [" - ", "/!\\", "‾‾‾"],
        blank_lines_before: SupportsIndex = 4,
        blank_lines_after: SupportsIndex = 4,
        stream: TextIO | None = None,
    ) -> None:
        """Initialize an upload panel.

        Args:
            total: A positive, finite number of units.
            event_name: The title displayed during the upload.
            color: A CSS3 color name, #RGB, or #RRGGBB hex value.
            icon: A string aligned with the event name, or a list of up to
                three strings for multiline text.
            stream: The text stream to write to. Defaults to stderr.
            blank_lines_before: Blank rows to place above the display.
            blank_lines_after: Blank rows to place below the display.

        Raises:
            TypeError: The total is not a float or integer-like object, or a
                blank-line count is not integer-like.
            ValueError: The total, event name, accent, icon, or padding is
                invalid.
        """
        self.total = total if isinstance(total, float) else index(total)
        if not 0 < self.total < float("inf"):
            raise ValueError("total must be positive and finite")
        self._blank_lines_before = index(blank_lines_before)
        self._blank_lines_after = index(blank_lines_after)
        if min(self._blank_lines_before, self._blank_lines_after) < 0:
            raise ValueError("blank line counts must be nonnegative")
        self._accent = _accent_code(color)
        self.completed: int | float = 0
        self._stream = sys.stderr if stream is None else stream
        encoding = getattr(self._stream, "encoding", None) or "utf-8"
        self._encoding = encoding
        self.event_name = _single_line(name, encoding).strip()
        if not self.event_name:
            raise ValueError("event_name must contain visible text")
        self._interactive = self._stream.isatty() and os.environ.get("TERM") != "dumb"
        self._color = self._interactive and "NO_COLOR" not in os.environ
        try:
            "┌─┐│└┘━≡".encode(encoding)
            self._unicode = True
        except UnicodeEncodeError:
            self._unicode = False
        self._icon, self._icon_width = _icon_rows(icon, encoding)
        self._closed = False
        self._rows = 0
        self._started_at: float | None = None
        self._finished_at: float | None = None
        self._footer_text: str | None = None

    def __enter__(self) -> ProgBar:
        """Draw the initial frame and return the progress bar."""
        self.update(self.completed)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Mark an unfinished upload as failed when the context exits.

        Args:
            exc_type: The type of the exception, if any.
            exc_value: The exception instance, if any.
            traceback: The traceback of the exception, if any.
        """
        if not self._closed:
            self._finish("FAILED")

    def __call__(
        self,
        completed: SupportsIndex | float,
        footer: str | None = None,
    ) -> None:
        """Set progress and optionally replace the runtime footer.

        Args:
            completed: The cumulative number of units uploaded.
            footer: Footer text. Omit it to keep the current footer.
        """
        self.update(completed, footer)

    def update(
        self,
        completed: SupportsIndex | float,
        footer: str | None = None,
    ) -> None:
        """Set the uploaded count, finishing automatically at the total.

        Args:
            completed: The cumulative number of units uploaded.
            footer: Footer text.
                Omit it to keep the current footer, which defaults to runtime.

        Raises:
            RuntimeError: The upload has already ended.
            TypeError: The count is not a float or integer-like object, or
                the footer is not a string.
            ValueError: The count falls outside the current progress and
                total.
        """
        if self._closed:
            raise RuntimeError("this upload has already ended")
        count = completed if isinstance(completed, float) else index(completed)
        if not self.completed <= count <= self.total:
            raise ValueError("completed must stay between the current count and total")
        if footer is not None:
            if not isinstance(footer, str):
                raise TypeError("footer must be a string")
            self._footer_text = _single_line(footer, self._encoding)
        if self._started_at is None:
            self._started_at = monotonic()
        self.completed = count
        if count == self.total:
            self._finish("COMPLETED")
        elif self._interactive:
            self._render()

    def _finish(self, result: Literal["COMPLETED", "FAILED"]) -> None:
        """Blink the result title, hold it briefly, and close the display."""
        self._finished_at = monotonic()
        try:
            if self._interactive:
                self._render(result, hide_title=True)
                sleep(0.25)
                self._render(result)
                sleep(0.5)
        finally:
            self._render(result, final=True)
            self._closed = True

    def _render(
        self,
        result: Literal["COMPLETED", "FAILED"] | None = None,
        *,
        final: bool = False,
        hide_title: bool = False,
    ) -> None:
        """Draw the frame or write a plain-text result for a redirected stream.

        Args:
            result: The title to display when the upload ends.
            final: Whether to end the frame and leave the cursor below it.
            hide_title: Whether to blank the title for the final blink.
        """
        if self.completed == self.total:
            progress = Fraction(1)
            percent = "100%"
        else:
            # Use the decimal spelling of floats so values like 0.29 display as 29%.
            completed = Fraction(
                str(self.completed) if isinstance(self.completed, float) else self.completed
            )
            total = Fraction(str(self.total) if isinstance(self.total, float) else self.total)
            progress = completed / total
            percent = f"{min(99, int(progress * 100))}%"
        footer_text = self._footer_text
        if footer_text is None:
            elapsed = 0.0
            if self._started_at is not None:
                end = monotonic() if self._finished_at is None else self._finished_at
                elapsed = end - self._started_at
            footer_text = f"RUNTIME: {elapsed:.2f}s"
        title = self.event_name if result is None else result
        if not self._interactive:
            self._stream.write(
                "\n" * self._blank_lines_before
                + f"{title} {percent}  {footer_text}"
                + "\n" * (1 + self._blank_lines_after)
            )
            self._stream.flush()
            return

        # Leave one column free so writing the frame never triggers a wrap.
        size = self._terminal_size()
        columns = max(1, size.columns - 1)
        if columns < _MIN_PANEL_COLUMNS or size.lines < 6:
            label_columns = columns - len(percent) - 1
            if result is not None and label_columns < len(title) <= columns:
                label, suffix = title, ""
            else:
                label, _ = _clip(title, max(0, label_columns))
                suffix = f" {percent}" if label else percent[-columns:]
            summary = label + suffix
            _, summary_width = _clip(summary, columns)
            margin = " " * ((size.columns - summary_width) // 2)
            if hide_title:
                summary = " " * len(label) + suffix
            rows = [margin + self._paint(summary)]
            if self._footer_text is not None and size.lines > 1:
                footer_line, footer_width = _clip(footer_text, columns)
                footer_margin = " " * ((size.columns - footer_width) // 2)
                rows.append(footer_margin + self._paint(footer_line))
        else:
            rows = self._panel(
                "" if hide_title else title, progress, percent, footer_text, columns
            )
        # Keep the whole panel visible even when requested padding exceeds the viewport.
        trailing_rows = min(self._blank_lines_after, max(0, size.lines - len(rows)))
        self._write_frame(rows, trailing_rows, final)

    def _panel(
        self,
        title: str,
        progress: Fraction,
        percent: str,
        footer_text: str,
        usable_columns: int,
    ) -> list[str]:
        """Build rows for a centered panel and its footer.

        Args:
            title: The title to place inside the panel.
            progress: The fraction of the total uploaded.
            percent: The formatted progress percentage.
            footer_text: The right-hand footer text.
            usable_columns: The number of terminal columns available to draw.

        Returns:
            The styled panel and footer rows, including their left margin.
        """
        top_left, top_right, bottom_left, bottom_right, side, rail, fill, meter = (
            "┌┐└┘│─━≡" if self._unicode else "++++|-=="
        )
        icon = self._icon
        gutter = self._icon_width + 1 if icon else 0
        if usable_columns - gutter < _MIN_PANEL_COLUMNS:
            icon = ()
            gutter = 0
        columns = min(usable_columns, _MAX_PANEL_COLUMNS + gutter)
        margin = " " * ((usable_columns + 1 - columns) // 2)
        width = columns - gutter - 2
        filled = int(width * progress + Fraction(1, 2))
        if self.completed < self.total:
            filled = min(filled, width - 1)
        top = top_left + fill * filled + rail * (width - filled) + top_right
        bottom = bottom_left + rail * width + bottom_right
        label_columns = width - 6
        title, title_width = _clip(title, label_columns)
        title += " " * (label_columns - title_width)
        panel = [top, f"{side} {title}{side}{meter * 3} {side}", bottom]
        if icon:
            panel = [f"{icon_row} {panel_row}" for icon_row, panel_row in zip(icon, panel)]

        indent = " " * (gutter + 2)
        available = columns - len(indent)
        progress_text = f"CURRENT PROGRESS {percent:>4}"
        _, footer_width = _clip(footer_text)
        gap = available - len(progress_text) - footer_width
        if gap >= 2:
            footer = [indent + progress_text + " " * gap + footer_text]
        else:
            if len(progress_text) > available:
                progress_text = f"PROGRESS {percent}"
            footer_text, footer_width = _clip(footer_text, columns)
            footer_indent = " " * min(len(indent), columns - footer_width)
            footer = [indent + progress_text, footer_indent + footer_text]

        return [margin + self._paint(line) for line in panel + footer]

    def _write_frame(self, rows: list[str], trailing_rows: int, final: bool) -> None:
        """Replace the live terminal frame and maintain its blank margins.

        Args:
            rows: The formatted content lines.
            trailing_rows: The number of blank rows to draw within the frame.
            final: Whether to leave the cursor below the completed display.
        """
        rows = rows + [""] * trailing_rows
        previous_rows = self._rows
        prefix = ""
        if previous_rows > 1:
            prefix = f"\033[{previous_rows - 1}A"
        elif not previous_rows:
            prefix = "\n" * self._blank_lines_before
        clear = ["\r" + row + "\033[K" for row in rows]
        extra = max(0, previous_rows - len(rows))
        clear.extend(["\r\033[K"] * extra)
        frame = prefix + "\n".join(clear)
        if extra:
            frame += f"\033[{extra}A"
        if final:
            frame += "\n" * (1 + self._blank_lines_after - trailing_rows)
        self._stream.write(frame)
        self._stream.flush()
        self._rows = len(rows)

    def _terminal_size(self) -> os.terminal_size:
        """Return the output terminal size or the platform fallback."""
        try:
            size = os.get_terminal_size(self._stream.fileno())
        except (AttributeError, OSError):
            return shutil.get_terminal_size()
        return size if size.columns and size.lines else shutil.get_terminal_size()

    def _paint(self, text: str) -> str:
        """Return text in the selected ANSI accent when color is enabled."""
        return f"\033[{self._accent}m{text}\033[0m" if self._color and text else text

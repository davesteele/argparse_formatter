# Copyright (c) 2019 David Steele <dsteele@gmail.com>
#
# SPDX-License-Identifier: GPL-2.0-or-later
# License-Filename: LICENSE
#

from argparse import HelpFormatter
import re as _re
import textwrap

INDENT_MATCH = r"( *)"
LIST_MATCH = r"( *)(([*\-+>]+|\w+\)|\w\.|\w+\:) +)"
TABLE_ROW = _re.compile(r"[ \t]*\|[^|\n]*\|.*\|[ \t]*")


class ParagraphHelpFormatter(HelpFormatter):
    """Help message formatter which respects paragraphs and bulleted lists.

    Only the name of this class is considered a public API. All the methods
    provided by the class are considered an implementation detail.
    """

    def _split_lines(self, text, width):
        return self._para_reformat(text, width)

    def _fill_text(self, text, width, indent):
        lines = self._para_reformat(text, width - len(indent))
        linearray = [indent + line if line else "" for line in lines]
        return "\n".join(linearray)

    def _indents(self, line):
        indent = 0
        submatch = 0

        indent_match = _re.match(INDENT_MATCH, line)
        if indent_match:
            indent = len(indent_match.group(1))

        list_match = _re.match(LIST_MATCH, line)
        if list_match:
            submatch = list_match.group(2)
            sub_indent = indent + len(submatch)
        else:
            sub_indent = indent

        return (indent, sub_indent)

    def _split_paragraphs(self, text):
        """Split text in to paragraphs of like-indented lines."""

        import textwrap

        text = textwrap.dedent(text).rstrip()
        text = _re.sub("\n\n[\n]+", "\n\n", text)

        last_sub_indent = None
        paragraphs = list()
        for line in text.splitlines():
            if TABLE_ROW.fullmatch(line):
                paragraphs.append(line.rstrip())
                last_sub_indent = None
                continue

            if not paragraphs:
                line = line.lstrip()
                if not line:
                    continue

            (indent, sub_indent) = self._indents(line)
            is_text = len(line.strip()) > 0

            if is_text and indent == sub_indent == last_sub_indent:
                # Only a single input line can be a table row.
                paragraphs[-1] += "\n" + line
            else:
                paragraphs.append(line)

            if is_text:
                last_sub_indent = sub_indent
            else:
                last_sub_indent = None

        return paragraphs

    def _para_reformat(self, text, width):
        """Reformat text, by paragraph."""

        import textwrap

        lines = list()
        for paragraph in self._split_paragraphs(text):
            if TABLE_ROW.fullmatch(paragraph):
                lines.append(paragraph)
                continue

            (indent, sub_indent) = self._indents(paragraph)

            paragraph = self._whitespace_matcher.sub(" ", paragraph).strip()
            new_lines = textwrap.wrap(
                text=paragraph,
                width=width,
                initial_indent=" " * indent,
                subsequent_indent=" " * sub_indent,
            )

            # Blank lines get eaten by textwrap, put it back
            lines.extend(new_lines or [""])

        return lines


class FlexiFormatter(ParagraphHelpFormatter):
    pass

class FlexiHelpFormatter(ParagraphHelpFormatter):
    pass

class ParagraphFormatter(ParagraphHelpFormatter):
    pass

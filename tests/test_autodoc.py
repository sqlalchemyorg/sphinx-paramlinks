from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Final
import unittest

_TAG: Final[re.Pattern[str]] = re.compile("<[^>]*>")


class AutodocTest(unittest.TestCase):
    def test_linked_parameter_keeps_its_type(self) -> None:
        for extensions in (
            ["sphinx_paramlinks", "sphinx_autodoc_typehints"],
            ["sphinx_autodoc_typehints", "sphinx_paramlinks"],
        ):
            with (
                self.subTest(extensions=extensions),
                TemporaryDirectory() as directory,
            ):
                source = Path(directory)
                (source / "conf.py").write_text(
                    "import sys\n"
                    f"sys.path.insert(0, {str(source)!r})\n"
                    f"extensions = ['sphinx.ext.autodoc', *{extensions!r}]\n"
                    "paramlinks_hyperlink_param = 'name'\n",
                    encoding="utf-8",
                )
                (source / "demo.py").write_text(
                    "def send(count: int) -> bool:\n"
                    '    """:param count: Number of messages."""\n'
                    "    return count > 0\n",
                    encoding="utf-8",
                )
                (source / "index.rst").write_text(
                    ".. autofunction:: demo.send\n", encoding="utf-8"
                )
                output = source / "html"
                subprocess.run(
                    [sys.executable, "-m", "sphinx", "-Wq", source, output],
                    check=True,
                )
                html = (output / "index.html").read_text(encoding="utf-8")
                target = "demo.send.params.count"
                self.assertIn(f'href="#{target}"', html)
                self.assertIn(f'id="{target}"', html)
                self.assertIn("count (int)", _TAG.sub("", html))

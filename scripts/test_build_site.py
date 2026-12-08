#!/usr/bin/env python3
"""Check that the student starter is published without instructor-only files."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import build_site


class SitePublicationTest(unittest.TestCase):
    def test_hidden_example_and_teacher_guide_are_not_published(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            projects = root / "projects"
            intro = projects / "hexagonal-architecture-intro"
            hidden = projects / "pedidos-hexagonal"
            hidden_jwt = projects / "spring-security-jwt"
            files = {
                intro / "README.md": "# Student starter",
                intro / "pom.xml": "<project/>",
                intro / "domain/pom.xml": "<project/>",
                intro / "application/pom.xml": "<project/>",
                intro / "infrastructure/pom.xml": "<project/>",
                intro / "infrastructure/src/main/java/Starter.java": "class Starter {}",
                intro / "index.html": '<script src="project-data.js"></script><a href="hexagonal-architecture-intro.zip">Download</a>',
                intro / "TEACHER_GUIDE.md": "Instructor-only solution",
                hidden / "README.md": "# Implemented solution",
                hidden / "src/main/java/Solution.java": "class Solution {}",
                hidden / "index.html": "Implemented example",
                hidden / "project-data.js": "Implemented source",
                hidden / "pedidos-hexagonal.zip": "Old download",
                hidden_jwt / "baseline/src/main/java/App.java": "class App {}",
                hidden_jwt / "solution/src/main/java/Jwt.java": "class Jwt {}",
                hidden_jwt / "teacher/TEACHER_GUIDE.md": "Instructor-only JWT guide",
            }
            for path, content in files.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            tracked = "\0".join(str(path.relative_to(root)) for path in files) + "\0"
            output = root / "_site"
            with patch.object(build_site, "ROOT", root), \
                    patch.object(build_site, "PROJECTS", projects), \
                    patch.object(build_site, "OUTPUT", output), \
                    patch.object(build_site.subprocess, "check_output", return_value=tracked.encode()):
                build_site.main()

            published = output / "projects/hexagonal-architecture-intro"
            self.assertTrue((published / "index.html").is_file())
            self.assertIn("project-data.js?v=", (published / "index.html").read_text())
            self.assertFalse((output / "projects/pedidos-hexagonal").exists())
            self.assertFalse((output / "projects/spring-security-jwt").exists())
            self.assertFalse((published / "TEACHER_GUIDE.md").exists())
            self.assertNotIn("Instructor-only solution", (published / "project-data.js").read_text())
            with zipfile.ZipFile(io.BytesIO((published / "hexagonal-architecture-intro.zip").read_bytes())) as bundle:
                self.assertIn("hexagonal-architecture-intro/domain/pom.xml", bundle.namelist())
                self.assertIn("hexagonal-architecture-intro/application/pom.xml", bundle.namelist())
                self.assertFalse(any("TEACHER_GUIDE" in name or "Solution.java" in name for name in bundle.namelist()))


if __name__ == "__main__":
    unittest.main()

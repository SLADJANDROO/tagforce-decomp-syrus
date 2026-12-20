"""Validate the Linux linker profile without a disc or system libraries."""
from pathlib import Path
import os
import runpy
import unittest
from unittest.mock import patch

LINKER = Path(__file__).resolve().parents[2] / "tools" / "host_link.py"


def config(**env):
    with patch.dict(os.environ, env, clear=True):
        return runpy.run_path(str(LINKER))


class Backends(unittest.TestCase):
    def test_native(self):
        build = config()
        self.assertIn("-lasound", build["LIBS"])
        self.assertIn("-lX11", build["LIBS"])
        self.assertNotIn("-lSDL3", build["LIBS"])

    def test_sdl(self):
        build = config(TAGFORCE_HOST_BACKEND="sdl")
        self.assertEqual(build["LIBS"].count("-lSDL3"), 1)
        self.assertNotIn("-lasound", build["LIBS"])
        self.assertNotIn("-lX11", build["LIBS"])
        self.assertIn("-Wl,--wrap=main", build["LIBS"])
        for name in ("KERNEL", "AUDIO", "VIDEO", "MEDIA", "SAVES"):
            self.assertIn("-DHOST_SDL_" + name, build["PCFLAGS"])

    def test_override(self):
        build = config(TAGFORCE_HOST_BACKEND="sdl", TAGFORCE_SAVE_BACKEND="posix")
        self.assertNotIn("-DHOST_SDL_SAVES", build["PCFLAGS"])

    def test_invalid(self):
        for env in ({"TAGFORCE_HOST_BACKEND": "bad"}, {"TAGFORCE_KERNEL_BACKEND": "sdl"},
                    {"TAGFORCE_VIDEO_BACKEND": "bad"}):
            with self.assertRaises(SystemExit):
                config(**env)


if __name__ == "__main__":
    unittest.main()

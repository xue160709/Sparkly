from __future__ import annotations

import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPT_DIR))

from validate_electron_foundation import validate


class ElectronFoundationTest(unittest.TestCase):
    def make_project(self, root: Path) -> None:
        package = {
            "packageManager": "npm@11.0.0",
            "main": "./out/main/index.js",
            "scripts": {
                "dev": "electron-vite dev --watch",
                "build": "electron-vite build",
                "preview": "electron-vite preview",
            },
            "dependencies": {
                "react": "^19.0.0",
                "react-dom": "^19.0.0",
            },
            "devDependencies": {
                "electron": "^43.0.0",
                "electron-vite": "^5.0.0",
            },
        }
        (root / "package.json").write_text(json.dumps(package), encoding="utf-8")
        (root / "package-lock.json").write_text("{}", encoding="utf-8")
        (root / "electron.vite.config.ts").write_text("export default {}", encoding="utf-8")
        (root / "src/main").mkdir(parents=True)
        (root / "src/preload").mkdir(parents=True)
        (root / "src/renderer").mkdir(parents=True)
        (root / "src/main/index.ts").write_text(
            "const windowOptions = { webPreferences: { contextIsolation: true } };\n"
            "if (process.env.ELECTRON_RENDERER_URL) {}\n",
            encoding="utf-8",
        )
        (root / "src/preload/index.ts").write_text(
            "import { contextBridge } from 'electron';\ncontextBridge.exposeInMainWorld('api', {});\n",
            encoding="utf-8",
        )
        (root / "src/renderer/index.html").write_text(
            '<script type="module" src="/src/main.tsx"></script>',
            encoding="utf-8",
        )

    def args(self, root: Path) -> argparse.Namespace:
        return argparse.Namespace(
            root=str(root),
            main=None,
            preload=None,
            renderer_html=None,
        )

    def test_valid_official_shape_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(root)
            self.assertEqual(validate(self.args(root)), [])

    def test_wrong_generator_shape_is_reported_before_business_work(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(root)
            package = json.loads((root / "package.json").read_text(encoding="utf-8"))
            package["scripts"]["dev"] = "vite"
            package["devDependencies"].pop("electron-vite")
            (root / "package.json").write_text(json.dumps(package), encoding="utf-8")
            failures = validate(self.args(root))
            self.assertTrue(any("electron-vite" in item for item in failures))
            self.assertTrue(any("scripts.dev" in item for item in failures))

    def test_security_and_lockfile_drift_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_project(root)
            (root / "yarn.lock").write_text("", encoding="utf-8")
            (root / "src/main/index.ts").write_text(
                "const options = { webPreferences: { nodeIntegration: true, sandbox: false } };\n",
                encoding="utf-8",
            )
            failures = validate(self.args(root))
            self.assertTrue(any("ELECTRON_RENDERER_URL" in item for item in failures))
            self.assertTrue(any("contextIsolation" in item for item in failures))
            self.assertTrue(any("nodeIntegration" in item for item in failures))
            self.assertTrue(any("sandbox" in item for item in failures))
            self.assertTrue(any("多个包管理器锁文件" in item for item in failures))


if __name__ == "__main__":
    unittest.main()

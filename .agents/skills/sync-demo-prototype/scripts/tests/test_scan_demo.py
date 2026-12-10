from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scan_demo.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("scan_demo", SCRIPT)
assert SPEC and SPEC.loader
scan_demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scan_demo)
VALIDATOR_SPEC = importlib.util.spec_from_file_location("validate_demo", SCRIPT.with_name("validate_demo.py"))
assert VALIDATOR_SPEC and VALIDATOR_SPEC.loader
validate_demo = importlib.util.module_from_spec(VALIDATOR_SPEC)
VALIDATOR_SPEC.loader.exec_module(validate_demo)
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "demo-prototype"


def args(root: Path, *, ack: bool = False) -> Namespace:
    return Namespace(
        root=str(root),
        output=None,
        max_text_bytes=scan_demo.TEXT_LIMIT_DEFAULT,
        max_file_bytes=scan_demo.FILE_WARNING_DEFAULT,
        max_files=500,
        max_images=100,
        no_write=False,
        report=False,
        prepare_pack=False,
        ack_changes=ack,
        design_resolution=None,
        resolution_note=None,
        analysis_file=None,
    )


class ScanDemoTests(unittest.TestCase):
    def copy_fixture(self) -> Path:
        root = Path(tempfile.mkdtemp(prefix="codenow-demo-test-"))
        shutil.copytree(FIXTURE, root, dirs_exist_ok=True)
        return root

    def manifest(self, root: Path) -> dict:
        return json.loads((root / "demo" / scan_demo.MANIFEST_NAME).read_text(encoding="utf-8"))

    def test_pending_changes_survive_rescan_until_acknowledged(self) -> None:
        root = self.copy_fixture()
        self.assertEqual(scan_demo.scan(args(root))[0], 0)
        self.assertTrue(self.manifest(root)["changes"]["ADDED"])
        self.assertEqual(scan_demo.scan(args(root, ack=True))[0], 0)
        self.assertFalse(any(self.manifest(root)["changes"].values()))

        page = root / "demo" / "index.html"
        page.write_text(page.read_text(encoding="utf-8") + "\n<!-- changed -->\n", encoding="utf-8")
        scan_demo.scan(args(root))
        first = self.manifest(root)["changes"]
        scan_demo.scan(args(root))
        second = self.manifest(root)["changes"]

        self.assertEqual(first, second)
        self.assertEqual([item["path"] for item in second["MODIFIED"]], ["demo/index.html"])
        scan_demo.scan(args(root, ack=True))
        self.assertFalse(any(self.manifest(root)["changes"].values()))

    def test_manifest_redacts_secret_like_visible_text_and_attributes(self) -> None:
        root = self.copy_fixture()
        secret = "secret123456789"
        (root / "demo" / "index.html").write_text(
            f'<html><head><title>Bearer {secret}</title></head>'
            f'<body><a href="/next?access_token={secret}">sk-{secret}</a></body></html>',
            encoding="utf-8",
        )

        scan_demo.scan(args(root))
        serialized = json.dumps(self.manifest(root), ensure_ascii=False)

        self.assertNotIn(secret, serialized)
        self.assertIn("[REDACTED]", serialized)

    def test_api_mapping_is_scoped_per_mock_or_page(self) -> None:
        root = self.copy_fixture()
        scan_demo.scan(args(root))
        gaps = {item["mock"]: item for item in self.manifest(root)["planning"]["apiMappingGaps"]}

        self.assertEqual(gaps["demo/mocks/users.json"]["missingFields"], [])
        self.assertIn("email", gaps["demo/mocks/admins.json"]["missingFields"])
        self.assertNotIn("email", gaps["demo/mocks/admins.json"]["mappedFields"])

    def test_generated_fixture_manifest_passes_current_schema_and_hash_validation(self) -> None:
        root = self.copy_fixture()
        scan_demo.scan(args(root))

        failures, warnings = validate_demo.validate(
            root,
            root / "demo" / scan_demo.MANIFEST_NAME,
            check_current=True,
            check_prd=True,
            allow_blocked=False,
        )

        self.assertEqual(failures, [])
        self.assertEqual(warnings, [])

    def test_acknowledgement_cannot_be_combined_with_no_write(self) -> None:
        root = self.copy_fixture()
        options = args(root, ack=True)
        options.no_write = True

        code, result = scan_demo.scan(options)

        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse((root / "demo" / scan_demo.MANIFEST_NAME).exists())

    def test_rename_and_delete_keep_stable_page_tombstones(self) -> None:
        root = self.copy_fixture()
        scan_demo.scan(args(root, ack=True))
        initial_pages = {page["source"]: page["page_id"] for page in self.manifest(root)["pages"]}

        (root / "demo" / "details.html").rename(root / "demo" / "admins.html")
        scan_demo.scan(args(root))
        renamed = self.manifest(root)["changes"]["RENAMED"]
        self.assertEqual(renamed[0]["page_id"], initial_pages["demo/details.html"])

        scan_demo.scan(args(root, ack=True))
        (root / "demo" / "index.html").unlink()
        scan_demo.scan(args(root))
        removed = self.manifest(root)["changes"]["REMOVED"]
        index_removal = next(item for item in removed if item["path"] == "demo/index.html")
        self.assertEqual(index_removal["page_id"], initial_pages["demo/index.html"])

    def test_image_only_fixture_uses_image_reference_mode(self) -> None:
        root = self.copy_fixture()
        for page in (root / "demo").glob("*.html"):
            page.unlink()

        code, _ = scan_demo.scan(args(root))

        self.assertEqual(code, 0)
        self.assertEqual(self.manifest(root)["mode"], "IMAGE_REFERENCE")

    def test_prepare_pack_is_stdout_only_and_keeps_full_manifest(self) -> None:
        root = self.copy_fixture()
        options = args(root)
        options.prepare_pack = True

        code, result = scan_demo.scan(options)
        manifest = self.manifest(root)

        self.assertEqual(code, 0)
        self.assertIn("preparePack", result)
        self.assertNotIn("preparePack", manifest)
        self.assertIn("files", manifest)
        self.assertNotIn("files", result["preparePack"])
        self.assertEqual(
            {group["page_id"] for group in result["preparePack"]["pageGroups"]},
            {page["page_id"] for page in manifest["pages"]},
        )

    def test_prepare_pack_groups_html_and_image_evidence_with_same_route(self) -> None:
        manifest = {
            "status": "READY",
            "mode": "HIGH_FIDELITY_HTML",
            "files": [
                {"path": "demo/code.html", "sha256": "a" * 64},
                {"path": "demo/home-screen.png", "sha256": "b" * 64},
            ],
            "pages": [
                {
                    "page_id": "page-home-image",
                    "source": "demo/home-screen.png",
                    "name": "首页截图",
                    "suggestedRoute": "/practice",
                    "components": ["统计卡"],
                    "interactions": [],
                    "visibleStates": ["default"],
                    "mockSources": [],
                    "confidence": "MEDIUM",
                },
                {
                    "page_id": "page-index-html",
                    "source": "demo/code.html",
                    "name": "首页",
                    "suggestedRoute": "/code",
                    "components": ["navigation"],
                    "interactions": [],
                    "visibleStates": ["default"],
                    "mockSources": [],
                    "confidence": "HIGH",
                },
            ],
            "mocks": [],
            "visualFingerprint": {},
            "designSystem": {},
            "changes": {"ADDED": [], "MODIFIED": [], "REMOVED": [], "RENAMED": []},
            "warnings": [],
            "blockingIssues": [],
            "unknowns": [],
        }

        pack = scan_demo.build_prepare_pack(manifest)

        self.assertEqual(len(pack["pageGroups"]), 1)
        group = pack["pageGroups"][0]
        self.assertEqual(group["page_id"], "page-index-html")
        self.assertEqual(group["route"], "/practice")
        self.assertEqual(group["memberPageIds"], ["page-home-image", "page-index-html"])
        self.assertEqual(
            [item["referenceType"] for item in group["evidence"]],
            ["HTML", "IMAGE"],
        )
        self.assertEqual(group["components"], ["navigation", "统计卡"])

    def test_prepare_pack_keeps_compact_planning_and_reports_evidence_gaps(self) -> None:
        manifest = {
            "status": "READY",
            "mode": "IMAGE_REFERENCE",
            "files": [{"path": "demo/screen.png", "sha256": "a" * 64}],
            "pages": [
                {
                    "page_id": "page-screen",
                    "source": "demo/screen.png",
                    "name": "页面截图",
                    "suggestedRoute": None,
                    "components": [],
                    "interactions": [],
                    "visibleStates": [],
                    "mockSources": [],
                    "confidence": "LOW",
                }
            ],
            "mocks": [],
            "planning": {
                "pageProgress": [
                    {
                        "page_id": "page-screen",
                        "status": "CONTRACTED",
                        "requiredViewports": ["1280x720"],
                        "coveredViewports": [],
                        "screenshotComparisons": [{"result": "PASS", "prototype": "secret-detail"}],
                    }
                ],
                "apiMappingGaps": [
                    {
                        "mock": "demo/mock.json",
                        "pageIds": ["page-screen"],
                        "mappedFields": ["id"],
                        "missingFields": ["title"],
                        "mappingRows": [{"demoMockField": "id", "apiField": "identifier"}],
                        "invalidRows": [],
                    }
                ],
                "evidenceWarnings": ["缺少成对截图"],
            },
            "visualFingerprint": {},
            "designSystem": {},
            "changes": {"ADDED": [], "MODIFIED": [], "REMOVED": [], "RENAMED": []},
            "warnings": [],
            "blockingIssues": [],
            "unknowns": [],
        }

        pack = scan_demo.build_prepare_pack(manifest)

        self.assertEqual(pack["planning"]["pageProgress"][0]["requiredViewports"], ["1280x720"])
        self.assertNotIn("screenshotComparisons", pack["planning"]["pageProgress"][0])
        self.assertNotIn("mappingRows", pack["planning"]["apiMappingGaps"][0])
        self.assertEqual(pack["planning"]["apiMappingGaps"][0]["missingFields"], ["title"])
        self.assertEqual(pack["evidenceGaps"]["missingRoutes"], ["page-screen"])
        self.assertEqual(pack["evidenceGaps"]["missingComponents"], ["page-screen"])
        self.assertEqual(pack["evidenceGaps"]["missingVisibleStates"], ["page-screen"])

    def test_symlink_input_is_blocked_without_overwriting_manifest(self) -> None:
        root = self.copy_fixture()
        scan_demo.scan(args(root))
        before = (root / "demo" / scan_demo.MANIFEST_NAME).read_text(encoding="utf-8")
        (root / "outside.txt").write_text("outside\n", encoding="utf-8")
        (root / "demo" / "escape.txt").symlink_to(root / "outside.txt")

        code, result = scan_demo.scan(args(root))

        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual((root / "demo" / scan_demo.MANIFEST_NAME).read_text(encoding="utf-8"), before)


if __name__ == "__main__":
    unittest.main()

import json
import os
import re
from pathlib import Path

import frappe
from frappe.tests import IntegrationTestCase

APP_ROOT = Path(__file__).resolve().parents[2]
PAGES_DIR = APP_ROOT / "briskrew" / "briskrew" / "page"
FRONTEND_DIR = APP_ROOT / "frontend"


class TestBriskrewScope(IntegrationTestCase):
	def test_all_page_fixtures_match_island_entries(self):
		build_js = (FRONTEND_DIR / "build-islands.mjs").read_text()
		entries = dict(
			re.findall(
				r'"(briskrew\.[a-z_]+)"\s*:\s*"(\./src/islands/[a-z_]+\.island\.js)"',
				build_js,
			)
		)
		self.assertEqual(len(entries), 12)

		pages = {}
		for path in sorted(PAGES_DIR.glob("*/*.json")):
			data = json.loads(path.read_text())
			self.assertEqual(data.get("doctype"), "Page")
			self.assertEqual(data.get("type"), "Frappe UI")
			self.assertEqual(data.get("module"), "Briskrew")
			pages[data["island"]] = data

		self.assertEqual(set(pages), set(entries))
		for entry_path in entries.values():
			self.assertTrue((FRONTEND_DIR / entry_path.lstrip("./")).is_file(), entry_path)

	def test_no_desk_emulator_or_hrms_fork_references(self):
		forbidden_files = ("compat.js", "DocForm.vue", "DocList.vue", "ReportView.vue")
		found = [
			str(p.relative_to(APP_ROOT))
			for p in (FRONTEND_DIR / "src").rglob("*")
			if p.name in forbidden_files
		]
		self.assertEqual(found, [])

		refs = []
		for p in (FRONTEND_DIR / "src").rglob("*"):
			if p.suffix not in (".js", ".vue", ".css"):
				continue
			text = p.read_text()
			if "hrms.briskrew" in text or "/assets/hrms/briskrew" in text:
				refs.append(str(p.relative_to(APP_ROOT)))
		self.assertEqual(refs, [])

	def test_legacy_flow_redirects(self):
		from briskrew.www.flow_redirect import resolve_flow_target

		self.assertEqual(resolve_flow_target("/flow"), "/desk/briskrew-home")
		self.assertEqual(resolve_flow_target("/flow/inbox"), "/desk/briskrew-inbox")
		self.assertEqual(resolve_flow_target("/flow/leave/apply"), "/desk/briskrew-apply-leave")
		self.assertEqual(resolve_flow_target("/flow/payroll/PR-0001"), "/desk/briskrew-payroll-review/PR-0001")
		self.assertEqual(resolve_flow_target("/flow/item/LAPTOP-01"), "/desk/briskrew-item-profile/LAPTOP-01")
		self.assertEqual(resolve_flow_target("/flow/asset/AST-01"), "/desk/briskrew-asset-profile/AST-01")
		self.assertEqual(resolve_flow_target("/flow/r/Leave Application"), "/desk/leave-application")

	def test_overviews_include_stock_and_assets(self):
		from briskrew.api.dashboards import AREAS

		self.assertLessEqual({"stock", "assets"}, set(AREAS))

	def test_briskrew_hooks_register_theme_and_redirects(self):
		app_css = frappe.get_hooks("app_include_css", app_name="briskrew")
		self.assertIn("/assets/briskrew/css/briskrew-tokens.css", app_css)
		self.assertIn("/assets/briskrew/css/briskrew-desk.css", app_css)
		self.assertTrue(os.path.isfile(APP_ROOT / "briskrew" / "public" / "css" / "briskrew-desk.css"))

	def test_all_twelve_pages_installed_in_site(self):
		expected = {
			"briskrew-home": "briskrew.home",
			"briskrew-inbox": "briskrew.inbox",
			"briskrew-my-leave": "briskrew.my_leave",
			"briskrew-apply-leave": "briskrew.apply_leave",
			"briskrew-attendance": "briskrew.attendance",
			"briskrew-people": "briskrew.people",
			"briskrew-leave-policies": "briskrew.leave_policies",
			"briskrew-payroll-review": "briskrew.payroll_review",
			"briskrew-stock-levels": "briskrew.stock_levels",
			"briskrew-item-profile": "briskrew.item_profile",
			"briskrew-asset-register": "briskrew.asset_register",
			"briskrew-asset-profile": "briskrew.asset_profile",
		}
		rows = frappe.get_all(
			"Page",
			filters={"module": "Briskrew"},
			fields=["name", "type", "island"],
		)
		installed = {row.name: (row.type, row.island) for row in rows}
		self.assertEqual(set(installed), set(expected))
		for name, island in expected.items():
			self.assertEqual(installed[name], ("Frappe UI", island))

	def test_dock_and_sidebars_in_boot(self):
		from frappe.boot import build_entity_module_map, get_module_sidebars

		dock = frappe.get_doc("Dock", "briskrew")
		self.assertEqual(dock.standard, 1)
		self.assertEqual(len(dock.items), 13)

		expected_sidebars = {row.link_to for row in dock.items if row.link_type == "Sidebar"}
		self.assertEqual(len(expected_sidebars), 13)

		db_sidebars = frappe.get_all(
			"Sidebar",
			filters={"app": "briskrew"},
			fields=["name", "module"],
		)
		self.assertEqual({row.name for row in db_sidebars}, expected_sidebars)
		self.assertTrue(all(row.module == "Briskrew" for row in db_sidebars))

		module_sidebars = get_module_sidebars()
		self.assertTrue(expected_sidebars.issubset(module_sidebars.keys()))

		entity_module = build_entity_module_map(module_sidebars)
		self.assertEqual(entity_module.get("Employee"), "Briskrew HR Setup")


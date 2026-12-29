from unittest.mock import patch

import frappe
from frappe.utils import flt

from hrms.tests.utils import HRMSTestSuite

from briskrew.api.api import boot
from briskrew.api.demo_inventory import seed
from briskrew.api.inventory import (
	asset_filters,
	asset_profile,
	asset_register,
	item_profile,
	stock_levels,
	stock_summary,
)

COMPANY = "_Test Company"


class TestBriskrewInventory(HRMSTestSuite):
	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(frappe.set_user, "Administrator")
		# Each test rolls back, so each one seeds (the seed skips what already exists).
		self.docs = seed(COMPANY)
		self.stores = frappe.db.get_value("Warehouse", {"warehouse_name": "Stores", "company": COMPANY})

	def test_stock_levels_flag_what_needs_reordering(self):
		rows = stock_levels(item_code="BR-INK", warehouse=self.stores)
		self.assertEqual(len(rows), 1)
		ink = rows[0]
		self.assertEqual(ink.reorder_level, 60)
		self.assertTrue(ink.below_reorder)
		self.assertEqual(ink.stock_uom, "Nos")

	def test_stock_levels_ignore_unknown_sort(self):
		rows = stock_levels(warehouse=self.stores, sort_by="actual_qty; select 1", sort_order="sideways")
		qtys = [flt(r.actual_qty) for r in rows]
		self.assertEqual(qtys, sorted(qtys, reverse=True))

	def test_stock_summary(self):
		res = stock_summary()
		self.assertIn(self.stores, res["warehouses"])
		self.assertGreaterEqual(res["below_reorder"], 1)
		self.assertGreater(res["stock_value"], 0)
		self.assertTrue(res["currency"])

	def test_item_profile(self):
		res = item_profile("BR-INK")
		self.assertEqual(res["item"]["name"], "BR-INK")
		self.assertTrue(res["ledger"])
		self.assertTrue(any(r.below_reorder for r in res["stock"]))
		self.assertEqual(res["totals"]["actual_qty"], sum(flt(r.actual_qty) for r in res["stock"]))
		self.assertGreaterEqual(res["open_requests"], 1)

	def test_item_profile_counts_batches_and_serial_numbers(self):
		self.assertIn("batches", item_profile("BR-PAPER")["counts"])
		self.assertIn("serial_nos", item_profile("BR-MONITOR")["counts"])

	def test_asset_register(self):
		res = asset_register(company=COMPANY)
		names = {a.name for a in res["assets"]}
		self.assertTrue(set(self.docs["assets"]) <= names)
		self.assertGreater(res["summary"]["book_value"], 0)
		self.assertEqual(res["summary"]["count"], len(res["assets"]))

		laptop = frappe.db.get_value("Asset", self.docs["assets"][0], "asset_name")
		found = asset_register(company=COMPANY, txt=laptop)["assets"]
		self.assertIn(self.docs["assets"][0], [a.name for a in found])
		self.assertEqual(asset_register(company=COMPANY, status="Scrapped", txt=laptop)["assets"], [])

	def test_asset_profile(self):
		res = asset_profile(self.docs["assets"][0])
		self.assertTrue(res["schedule"])
		self.assertTrue(res["asset"]["next_depreciation_date"])
		self.assertTrue(res["movements"])
		self.assertIn("Office IT Equipment", asset_filters()["categories"])

	def test_screens_respect_permissions(self):
		frappe.set_user("Guest")
		self.assertRaises(frappe.PermissionError, item_profile, "BR-INK")
		self.assertRaises(frappe.PermissionError, asset_profile, self.docs["assets"][0])
		self.assertEqual(asset_register()["assets"], [])
		self.assertEqual(stock_levels(), [])

	def test_boot_carries_desk_lookups(self):
		desk = boot()["desk"]
		self.assertIn(":Company", {d["doctype"] for d in desk["docs"]})
		self.assertIsInstance(desk["user_permissions"], dict)

	def test_get_list_calls_disable_default_page_limit(self):
		with patch.object(frappe, "get_list", wraps=frappe.get_list) as spy:
			stock_summary()
			item_profile("BR-INK")
			asset_filters()
		for call in spy.call_args_list:
			has_limit = call.kwargs.get("limit_page_length") == 0 or call.kwargs.get("limit") is not None
			self.assertTrue(has_limit, f"Missing explicit limit on get_list({call.args}, {call.kwargs})")

	def test_asset_filters_statuses_keep_canonical_values_when_translated(self):
		with patch("briskrew.api.inventory._", side_effect=lambda s: f"TR:{s}"):
			statuses = asset_filters()["statuses"]
		self.assertTrue(statuses)
		by_value = {s["value"]: s["label"] for s in statuses}
		self.assertEqual(by_value["Scrapped"], "TR:Scrapped")
		self.assertEqual(by_value["In Maintenance"], "TR:In Maintenance")
		self.assertEqual(asset_register(company=COMPANY, status="Scrapped")["assets"], [])

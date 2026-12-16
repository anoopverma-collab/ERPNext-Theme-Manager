"""One round of deep functional tests: endpoints as real roles, settings gates, every pre-built
theme end to end, cache behavior, input abuse and the "do not override Frappe" footprint.
Everything runs inside a transaction that tearDown rolls back."""

import json
import re

import frappe
from frappe.tests import IntegrationTestCase

from theme_manager import api
from theme_manager.api import ThemeService
from theme_manager.install import seed_themes
from theme_manager.presets import PRESETS
from theme_manager.tests.helpers import clean_state, clear_caches, make_theme, make_user

PLAIN = "tm_fn_plain@example.com"
DESIGNER = "tm_fn_designer@example.com"
ADMIN = "tm_fn_admin@example.com"
ENDPOINTS = (api.get_active_theme, api.get_themes, api.apply_theme, api.reset_theme, api.preview_variables)
SAFE_VALUE = re.compile(r"^[#0-9A-Za-z .,%()\"'_/-]*$")


class FunctionalCase(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		clean_state()
		for user, roles in ((PLAIN, ["Desk User"]), (DESIGNER, ["Theme Designer"]), (ADMIN, ["Theme Administrator"])):
			make_user(user, roles)
		self.set_setting("enable_theme_manager", 1)
		self.set_setting("allow_user_customization", 1)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		clear_caches()

	def set_setting(self, field, value):
		frappe.db.set_single_value("Theme Manager Settings", field, value)
		frappe.clear_document_cache("Theme Manager Settings", "Theme Manager Settings")


class TestEndpoints(FunctionalCase):
	def test_guest_cannot_call_any_endpoint(self):
		frappe.set_user("Guest")
		for fn in ENDPOINTS:
			with self.subTest(endpoint=fn.__name__):
				self.assertRaises(frappe.PermissionError, frappe.is_whitelisted, fn)

	def test_endpoints_only_accept_their_http_methods(self):
		allowed = frappe.allowed_http_methods_for_whitelisted_func
		for fn in (api.get_active_theme, api.get_themes):
			# Newer Frappe also lets a GET endpoint answer QUERY, a safe read-only method, and stores a tuple.
			self.assertIn("GET", allowed[fn], fn.__name__)
			self.assertFalse({"POST", "PUT", "DELETE"} & set(allowed[fn]), f"{fn.__name__} accepts a write method")
		for fn in (api.apply_theme, api.reset_theme, api.preview_variables):
			self.assertEqual(list(allowed[fn]), ["POST"], fn.__name__)

	def test_boot_adds_a_payload_for_users_and_nothing_for_guest(self):
		boot = frappe._dict()
		frappe.set_user("Guest")
		api.boot_session(boot)
		self.assertNotIn("theme_manager", boot)
		frappe.set_user(PLAIN)
		api.boot_session(boot)
		self.assertEqual(
			set(boot.theme_manager), {"enabled", "theme", "source", "css", "scheme", "animation", "can_customize", "can_manage"}
		)

	def test_library_hides_other_users_drafts_from_a_plain_user(self):
		make_theme("tm_fn_draft", status="Draft")  # owner Administrator
		frappe.set_user(PLAIN)
		names = {t["name"] for t in api.get_themes()}
		self.assertNotIn("tm_fn_draft", names)
		self.assertIn("modern_dark", names)
		frappe.set_user(ADMIN)
		self.assertIn("tm_fn_draft", {t["name"] for t in api.get_themes()})

	def test_plain_user_scope_rules(self):
		frappe.set_user(PLAIN)
		self.assertEqual(api.apply_theme("modern_dark", "User")["theme"], "modern_dark")
		self.assertRaises(frappe.PermissionError, api.apply_theme, "modern_dark", "Organization")
		self.assertRaises(frappe.PermissionError, api.reset_theme, "Organization")
		self.assertIsNone(api.reset_theme("User")["theme"])

	def test_apply_rejects_unknown_draft_and_bad_scope(self):
		make_theme("tm_fn_hidden", status="Draft")
		frappe.set_user(PLAIN)
		for theme in ("no_such_theme", "tm_fn_hidden", "", "modern_dark'; drop table tabUser; --"):
			with self.subTest(theme=theme):
				self.assertRaises(Exception, api.apply_theme, theme, "User")
		self.assertRaises(Exception, api.apply_theme, "modern_dark", "Galaxy")

	def test_user_choice_is_refused_when_customization_is_off(self):
		self.set_setting("allow_user_customization", 0)
		frappe.set_user(PLAIN)
		self.assertRaises(Exception, api.apply_theme, "modern_dark", "User")

	def test_apply_clears_the_users_boot_cache(self):
		frappe.set_user(PLAIN)
		frappe.cache.hset("bootinfo", PLAIN, {"stale": 1})
		api.apply_theme("modern_light", "User")
		self.assertFalse(frappe.cache.hget("bootinfo", PLAIN))

	def test_preview_rejects_oversize_and_bad_json(self):
		frappe.set_user(PLAIN)
		self.assertRaises(Exception, api.preview_variables, "x" * (api.MAX_PREVIEW_PAYLOAD + 1))
		self.assertRaises(Exception, api.preview_variables, "{not json")

	def test_preview_output_is_safe_whatever_goes_in(self):
		hostile = {
			"primary_colour": "red; } body { display:none",
			"text_colour": "#12345;}</style><script>alert(1)</script>",
			"font_family": "Arial; } * { x: y",
			"border_radius": "9px; } a { b: c",
			"icon_colour": "url(javascript:alert(1))",
			"animation_style": "Disco; }",
			"line_height": "1e99",
		}
		out = api.preview_variables(json.dumps(hostile))
		for name, value in out.items():
			with self.subTest(variable=name):
				self.assertRegex(str(value), SAFE_VALUE)
				self.assertNotIn("}", str(value))
				self.assertNotIn("<", str(value))


class TestResolutionChain(FunctionalCase):
	def assign(self, theme, level="User", target=PLAIN, status="Active"):
		field = "user" if level == "User" else "company"
		return frappe.get_doc(
			{"doctype": "Theme Assignment", "theme": theme, "assignment_level": level, field: target, "effective_status": status}
		).insert()

	def test_full_chain_and_fallthrough(self):
		"""preference > user assignment > organization default > standard, and each falls through when removed."""
		frappe.set_user("Administrator")
		ThemeService().apply("minimal_grey", "Organization")
		self.assign("modern_light")
		frappe.set_user(PLAIN)
		api.apply_theme("modern_dark", "User")
		self.assertEqual(ThemeService().resolve(), ("modern_dark", "User preference"))
		api.reset_theme("User")
		self.assertEqual(ThemeService().resolve(), ("modern_light", "User assignment"))
		frappe.set_user("Administrator")
		frappe.db.set_value("Theme Assignment", {"user": PLAIN}, "effective_status", "Inactive")
		frappe.set_user(PLAIN)
		self.assertEqual(ThemeService().resolve(), ("minimal_grey", "Organization default"))
		frappe.set_user("Administrator")
		ThemeService().reset("Organization")
		frappe.set_user(PLAIN)
		self.assertEqual(ThemeService().resolve(), (None, None))

	def test_an_inactive_theme_is_skipped_not_applied(self):
		frappe.set_user("Administrator")
		ThemeService().apply("minimal_grey", "Organization")
		theme = make_theme("tm_fn_off")
		self.assign(theme.name)
		theme.status = "Inactive"
		theme.save()
		frappe.set_user(PLAIN)
		self.assertEqual(ThemeService().resolve()[0], "minimal_grey")

	def test_one_active_assignment_per_target(self):
		self.assign("modern_dark")
		self.assertRaises(frappe.ValidationError, self.assign, "modern_light")


class TestSettingsGates(FunctionalCase):
	def payload_for(self, theme="modern_dark"):
		frappe.set_user("Administrator")
		ThemeService().apply(theme, "User")
		return ThemeService().payload()

	def test_disabled_manager_gives_standard_erpnext(self):
		self.payload_for()
		self.set_setting("enable_theme_manager", 0)
		self.assertEqual(ThemeService().payload()["css"], "")
		self.assertIsNone(ThemeService().payload()["theme"])

	def test_animations_gate(self):
		self.assertIn("@keyframes", self.payload_for("modern_dark")["css"])
		self.set_setting("allow_animations", 0)
		out = ThemeService().payload()
		self.assertNotIn("@keyframes", out["css"])
		self.assertIsNone(out["animation"])

	def test_custom_css_gate(self):
		self.set_setting("allow_custom_css", 1)
		theme = make_theme("tm_fn_css", custom_css=".tm-fn-marker { color: red; }")
		ThemeService().apply(theme.name, "User")
		self.assertIn("tm-fn-marker", ThemeService().payload()["css"])
		self.set_setting("allow_custom_css", 0)
		self.assertNotIn("tm-fn-marker", ThemeService().payload()["css"])

	def test_blocked_custom_css_is_refused_on_save(self):
		self.set_setting("allow_custom_css", 1)
		for bad in ("@import url(x);", "a{background:url(javascript:x)}", "a{x:expression(1)}", "<style>", "a>b{}"):
			with self.subTest(css=bad):
				self.assertRaises(frappe.ValidationError, make_theme, "tm_fn_bad", custom_css=bad)


class TestEveryPrebuiltTheme(FunctionalCase):
	def test_each_theme_applies_and_builds_clean_css(self):
		frappe.set_user("Administrator")
		for preset in PRESETS:
			code = preset["theme_code"]
			with self.subTest(theme=code):
				out = ThemeService().apply(code, "User")
				css = out["css"]
				self.assertEqual(out["theme"], code)
				self.assertEqual(css.count("{"), css.count("}"))
				for junk in ("None", "undefined", "NaN", "</style", "javascript:", "@import", "[object"):
					self.assertNotIn(junk, css)
				self.assertLess(len(css), 40_000, "payload stays small")
				if code == "erpnext_classic":
					self.assertEqual(css.strip(), "", "Classic overrides nothing")
				else:
					self.assertIn("--primary", css)
					self.assertIn(out["scheme"], ("light", "dark"))

	def test_prebuilt_themes_are_locked_and_undeletable(self):
		for preset in PRESETS:
			doc = frappe.get_doc("Theme", preset["theme_code"])
			with self.subTest(theme=doc.name):
				doc.primary_colour = "#000000"
				self.assertRaises(frappe.ValidationError, doc.save)
				self.assertRaises(frappe.ValidationError, doc.delete)


class TestThemeLifecycle(FunctionalCase):
	def test_seeding_twice_adds_nothing(self):
		before = frappe.db.count("Theme")
		seed_themes()
		seed_themes()
		self.assertEqual(before, frappe.db.count("Theme"))

	def test_a_designer_makes_a_theme_and_a_plain_user_applies_it(self):
		frappe.set_user(DESIGNER)
		theme = make_theme("tm_fn_flow", primary_colour="#112233")
		frappe.set_user(PLAIN)
		self.assertEqual(api.apply_theme(theme.name, "User")["theme"], theme.name)

	def test_bad_colours_are_refused(self):
		for bad in ("red", "#12", "#GGGGGG", "#1234567", "rgb(1,2,3)", "#fff; x"):
			with self.subTest(colour=bad):
				self.assertRaises(frappe.ValidationError, make_theme, "tm_fn_colour", primary_colour=bad)

	def test_a_theme_in_use_cannot_be_deleted(self):
		theme = make_theme("tm_fn_inuse")
		frappe.set_user(PLAIN)
		api.apply_theme(theme.name, "User")
		frappe.set_user("Administrator")
		self.assertRaises(frappe.LinkExistsError, frappe.delete_doc, "Theme", theme.name)

	def test_duplicate_leaves_the_source_alone(self):
		source = make_theme("tm_fn_src", primary_colour="#445566")
		copy = frappe.get_doc("Theme", frappe.get_doc("Theme", source.name).duplicate("tm_fn_copy"))
		self.assertEqual(copy.primary_colour, "#445566")
		self.assertEqual(copy.status, "Active")
		self.assertEqual(frappe.db.get_value("Theme", source.name, "status"), "Active")

	def test_patches_run_twice_without_changing_anything(self):
		from theme_manager.patches import add_enterprise_themes, number_prebuilt_theme_names, refresh_prebuilt_themes

		def snapshot():
			return frappe.db.sql("select name, theme_name, primary_colour, animation_style from tabTheme order by name")

		before = snapshot()
		for patch in (refresh_prebuilt_themes, add_enterprise_themes, number_prebuilt_theme_names):
			patch.execute()
			patch.execute()
		self.assertEqual(before, snapshot())


class TestFrappeFootprint(FunctionalCase):
	"""The app adds to Frappe. It must not replace or hook into core behavior."""

	OVERRIDES = (
		"override_whitelisted_methods", "override_doctype_class", "extend_doctype_class", "doc_events",
		"permission_query_conditions", "has_permission", "fixtures", "scheduler_events",
		"override_doctype_dashboards", "before_request", "after_request", "auth_hooks",
	)

	def test_app_declares_no_override_hooks(self):
		hooks = frappe.get_hooks(app_name="theme_manager")
		for key in self.OVERRIDES:
			with self.subTest(hook=key):
				self.assertFalse(hooks.get(key), f"{key} is set")

	def test_app_writes_nothing_onto_standard_doctypes(self):
		for doctype in ("Custom Field", "Property Setter", "Client Script", "Server Script"):
			with self.subTest(doctype=doctype):
				self.assertEqual(frappe.db.count(doctype, {"module": "Theme Manager"}), 0)

	def test_only_own_doctypes_and_page_exist_in_the_module(self):
		own = {"Theme", "Theme Assignment", "Theme Component", "Theme Manager Settings", "User Theme Preference"}
		self.assertEqual(set(frappe.get_all("DocType", {"module": "Theme Manager"}, pluck="name")), own)
		self.assertEqual(frappe.get_all("Page", {"module": "Theme Manager"}, pluck="name"), ["theme-manager"])

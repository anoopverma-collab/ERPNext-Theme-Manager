// Fields that change how a theme looks. Keep in step with CONFIG_FIELDS in css.py.
const LOOK_FIELDS = [
	"primary_colour", "secondary_colour", "background_colour", "content_background", "form_background",
	"header_colour", "sidebar_colour", "text_colour", "secondary_text", "button_colour",
	"link_colour", "border_colour", "success_colour", "warning_colour", "error_colour",
	"highlight_colour", "font_family", "font_size", "heading_font_size", "body_font_size",
	"label_font_size", "font_weight", "line_height", "sidebar_visibility", "sidebar_width",
	"header_height", "content_spacing", "border_radius", "button_shape", "animation_style", "loader_style",
	"icon_colour", "active_icon_colour", "icon_size", "icon_weight",
];

const ORGANIZATION_ALERT = __("Organization theme set. Users who chose their own theme keep it.");

frappe.ui.form.on("Theme", {
	after_save() {
		// The realtime event does the same. This covers a desk without a realtime connection.
		theme_manager.loader.refresh();
	},

	refresh(frm) {
		frm.trigger("setup_preview");
		frm.trigger("add_buttons");
		frm.trigger("lock_system_theme");
		frm.set_df_property("base_theme", "only_select", true);
	},

	base_theme(frm) {
		// Copy the base theme's look into this new theme. The base is never changed.
		if (!frm.is_new() || !frm.doc.base_theme) return;
		frappe.db.get_doc("Theme", frm.doc.base_theme).then((base) => {
			LOOK_FIELDS.forEach((field) => frm.set_value(field, base[field]));
		});
	},

	setup_preview(frm) {
		// refresh runs again after every save. Add the preview section once, then only update it.
		if (frm.tm_preview && document.body.contains(frm.tm_preview.$root[0])) {
			frm.trigger("update_preview");
			return;
		}
		const section = frm.dashboard.add_section("<div class='tm-preview-host'></div>", __("Live Preview"));
		frm.tm_preview = new theme_manager.PreviewPane($(section).find(".tm-preview-host"));
		frm.trigger("update_preview");
	},

	update_preview(frm) {
		if (!frm.tm_preview) return;
		const values = Object.fromEntries(LOOK_FIELDS.map((field) => [field, frm.doc[field]]));
		frm.tm_preview.show(values);
	},

	add_buttons(frm) {
		if (frm.is_new()) return;
		const run = (fn) => () => fn(frm);

		if (frm.doc.status === "Active") {
			frm.add_custom_button(__("Apply to Me"), run(apply_for_me), __("Theme"));
			if (frappe.model.can_create("Theme")) {
				frm.add_custom_button(__("Apply to Everyone"), run(apply_for_everyone), __("Theme"));
			}
		}
		frm.add_custom_button(__("Save as New"), run(duplicate), __("Theme"));
		frm.add_custom_button(__("Reset My Theme"), run(reset_mine), __("Theme"));
	},

	lock_system_theme(frm) {
		if (!frm.doc.is_system) return;
		frm.set_read_only();
		frm.set_intro(__("Pre-built theme. Use Save as New to make your own version."), "blue");
	},
});

// One handler per look field keeps the preview in step with every edit.
LOOK_FIELDS.forEach((field) => {
	frappe.ui.form.on("Theme", field, (frm) => {
		clearTimeout(frm.tm_timer);
		frm.tm_timer = setTimeout(() => frm.trigger("update_preview"), 250);
	});
});

function apply_for_me(frm) {
	if (frm.is_dirty()) return frappe.msgprint(__("Save the theme first. Saving does not apply it."));
	call_apply("theme_manager.api.apply_theme", { theme: frm.doc.name, scope: "User" });
}

function apply_for_everyone(frm) {
	if (frm.is_dirty()) return frappe.msgprint(__("Save the theme first. Saving does not apply it."));
	frappe.confirm(__("Make {0} the theme for everyone who has not chosen their own? Users who chose their own theme keep it.", [frm.doc.theme_name]), () =>
		call_apply("theme_manager.api.apply_theme", { theme: frm.doc.name, scope: "Organization" }, ORGANIZATION_ALERT)
	);
}

function reset_mine() {
	frappe.confirm(__("Reset to the organization default?"), () =>
		call_apply("theme_manager.api.reset_theme", { scope: "User" })
	);
}

function duplicate(frm) {
	frappe.prompt(
		{ fieldname: "theme_name", fieldtype: "Data", label: __("New Theme Name"), reqd: 1 },
		(values) => frm.call("duplicate", values).then((r) => frappe.set_route("Form", "Theme", r.message)),
		__("Save as New Theme")
	);
}

function call_apply(method, args, message = __("Theme updated")) {
	frappe.xcall(method, args).then((payload) => {
		theme_manager.loader.update(payload);
		frappe.show_alert({ message, indicator: "green" });
	});
}

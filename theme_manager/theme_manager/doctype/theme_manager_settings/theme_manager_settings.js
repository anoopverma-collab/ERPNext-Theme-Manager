// Pick an existing theme. New themes are made in the Theme form, not from a link field.
frappe.ui.form.on("Theme Manager Settings", {
	refresh(frm) {
		frm.set_df_property("default_theme", "only_select", true);
	},
});

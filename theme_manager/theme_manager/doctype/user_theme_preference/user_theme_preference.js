// Pick an existing theme. New themes are made in the Theme form, not from a link field.
frappe.ui.form.on("User Theme Preference", {
	refresh(frm) {
		frm.set_df_property("selected_theme", "only_select", true);
	},
});

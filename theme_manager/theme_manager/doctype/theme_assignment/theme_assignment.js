// Pick an existing theme. New themes are made in the Theme form, not from a link field.
frappe.ui.form.on("Theme Assignment", {
	refresh(frm) {
		frm.set_df_property("theme", "only_select", true);
	},
});

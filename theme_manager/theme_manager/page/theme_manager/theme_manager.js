frappe.pages["theme-manager"].on_page_load = function (wrapper) {
	new ThemeLibraryPage(wrapper);
};

frappe.pages["theme-manager"].on_page_show = function () {
	const page = frappe.pages["theme-manager"].library;
	if (page) page.load();
};

const SWATCH_FIELDS = ["primary_colour", "header_colour", "sidebar_colour", "background_colour", "content_background"];

class ThemeLibraryPage {
	constructor(wrapper) {
		this.page = frappe.ui.make_app_page({ parent: wrapper, title: __("Theme Manager"), single_column: true });
		frappe.pages["theme-manager"].library = this;
		this.selected = null;
		this.themes = [];
		this.make_layout();
		this.add_actions();
	}

	load() {
		frappe.xcall("theme_manager.api.get_themes", {}, "GET").then((themes) => {
			this.themes = themes;
			this.render_cards();
			// Open the applied theme first, so the page never starts empty.
			const applied = themes.find((t) => t.is_applied);
			this.select(this.selected || (applied || themes[0] || {}).name);
		});
	}

	select(name) {
		const theme = this.themes.find((t) => t.name === name);
		if (!theme) return;
		this.selected = name;
		this.$grid.find(".tm-theme-card").removeClass("tm-selected-card").attr("aria-pressed", "false");
		this.$grid
			.find(`[data-theme="${CSS.escape(name)}"]`)
			.addClass("tm-selected-card")
			.attr("aria-pressed", "true");
		this.preview.show(theme);
		this.render_detail(theme);
	}

	make_layout() {
		this.$body = $(this.page.main).html(`
			<div class="tm-layout">
				<div class="tm-library"><div class="tm-card-grid"></div></div>
				<div class="tm-detail">
					<div class="tm-detail-head"></div>
					<div class="tm-preview-host"></div>
				</div>
			</div>`);
		this.$grid = this.$body.find(".tm-card-grid");
		this.$detail = this.$body.find(".tm-detail-head");
		this.preview = new theme_manager.PreviewPane(this.$body.find(".tm-preview-host"));
	}

	add_actions() {
		if (frappe.model.can_create("Theme")) {
			this.page.set_primary_action(__("New Theme"), () => frappe.new_doc("Theme"));
		}
		this.page.add_menu_item(__("Reset My Theme"), () => this.reset("User"));
		if (frappe.model.can_create("Theme")) {
			this.page.add_menu_item(__("Reset Organization Theme"), () => this.reset("Organization"));
		}
		if (frappe.model.can_read("Theme Assignment")) {
			this.page.add_menu_item(__("Theme Assignments"), () => frappe.set_route("List", "Theme Assignment"));
		}
		if (frappe.model.can_write("Theme Manager Settings")) {
			this.page.add_menu_item(__("Settings"), () => frappe.set_route("Form", "Theme Manager Settings"));
		}
	}

	render_cards() {
		this.$grid.empty();
		this.themes.forEach((theme) => this.$grid.append(this.card_html(theme)));
		this.$grid.find(".tm-theme-card").on("click", (e) => this.select($(e.currentTarget).data("theme")));
		this.$grid.find(".tm-theme-card").on("keydown", (e) => {
			if (e.key === "Enter" || e.key === " ") {
				e.preventDefault();
				this.select($(e.currentTarget).data("theme"));
			}
		});
	}

	card_html(theme) {
		const esc = frappe.utils.escape_html;
		const colours = SWATCH_FIELDS.map((field) => theme[field]);
		// Classic sets no colours. Say so, instead of showing an empty bar.
		const swatches = colours.some(Boolean)
			? `<div class="tm-swatches">${colours
					.map((c) => `<span style="background:${esc(c || "transparent")}"></span>`)
					.join("")}</div>`
			: `<div class="tm-swatches tm-swatches-empty">${__("Standard ERPNext")}</div>`;
		const applied = theme.is_applied ? `<span class="indicator-pill green">${__("Applied")}</span>` : "";
		const draft = theme.status !== "Active" ? `<span class="indicator-pill orange">${__(theme.status)}</span>` : "";
		return `
			<div class="tm-theme-card" role="button" tabindex="0" aria-pressed="false" data-theme="${esc(theme.name)}">
				${swatches}
				<div class="tm-card-title"><b>${esc(theme.theme_name)}</b>${applied}${draft}</div>
				<p class="tm-card-desc">${esc(theme.description || "")}</p>
			</div>`;
	}

	render_detail(theme) {
		const esc = frappe.utils.escape_html;
		const boot = frappe.boot.theme_manager || {};
		const source = theme.is_applied && boot.source ? ` · ${__(boot.source)}` : "";
		const applied = theme.is_applied ? `<span class="indicator-pill green">${__("Applied")}</span>` : "";
		this.$detail.html(`
			<div class="tm-detail-title"><h3>${esc(theme.theme_name)}</h3>${applied}</div>
			<p class="tm-detail-meta">${__(theme.theme_type)} ${__("theme")}${esc(source)}</p>
			<div class="tm-detail-actions"></div>`);

		const actions = this.$detail.find(".tm-detail-actions");
		const add = (label, fn, style = "btn-default") =>
			$(`<button class="btn btn-sm ${style}">${label}</button>`).appendTo(actions).on("click", fn);
		actions.css({ display: "flex", gap: "8px", flexWrap: "wrap" });

		if (theme.status === "Active") {
			add(__("Apply to Me"), () => this.apply(theme, "User"), "btn-primary");
			if (frappe.model.can_create("Theme")) {
				add(__("Apply to Everyone"), () => this.apply(theme, "Organization"));
			}
		}
		add(__("Open"), () => frappe.set_route("Form", "Theme", theme.name));
	}

	apply(theme, scope) {
		const run = () =>
			frappe.xcall("theme_manager.api.apply_theme", { theme: theme.name, scope }).then((payload) => this.done(payload, scope));
		if (scope !== "Organization") return run();
		frappe.confirm(
			__("Make {0} the theme for everyone who has not chosen their own? Users who chose their own theme keep it.", [theme.theme_name]),
			run
		);
	}

	reset(scope) {
		frappe.confirm(__("Restore the default appearance?"), () =>
			frappe.xcall("theme_manager.api.reset_theme", { scope }).then((payload) => this.done(payload))
		);
	}

	done(payload, scope) {
		theme_manager.loader.update(payload);
		const message =
			scope === "Organization"
				? __("Organization theme set. Users who chose their own theme keep it.")
				: __("Theme updated");
		frappe.show_alert({ message, indicator: "green" });
		this.load();
	}
}

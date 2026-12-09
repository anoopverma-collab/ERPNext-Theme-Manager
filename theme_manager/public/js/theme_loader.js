// Applies the resolved theme to the desk and powers the designer preview.
// The server builds all CSS. This file only places it in the page.

frappe.provide("theme_manager");

theme_manager.ThemeLoader = class ThemeLoader {
	constructor() {
		this.style_id = "theme-manager-style";
	}

	// Show the CSS from a payload, or remove ours when the manager is off.
	render(payload) {
		if (!payload || !payload.enabled || !payload.css) {
			this.remove();
			return;
		}
		let style = document.getElementById(this.style_id);
		if (!style) {
			style = document.createElement("style");
			style.id = this.style_id;
			document.head.appendChild(style); // last in <head>, so it wins over core CSS
		}
		style.textContent = payload.css; // textContent: never parsed as HTML
		this.pin_scheme(payload.scheme);
		this.track_pointer(payload.animation === "Spotlight");
	}

	// Use after Apply or Reset so the desk changes without a reload.
	update(payload) {
		frappe.boot.theme_manager = payload;
		this.render(payload);
	}

	// Fetch the theme again, e.g. after the server says it changed. Waits a moment so a burst is one call.
	refresh() {
		clearTimeout(this.refresh_timer);
		this.refresh_timer = setTimeout(
			// get_active_theme allows GET only, and xcall sends POST.
			() =>
				frappe.call({
					method: "theme_manager.api.get_active_theme",
					type: "GET",
					callback: (response) => this.update(response.message),
				}),
			300
		);
	}

	// The server sends this event when a theme, an assignment or a setting changes.
	listen() {
		if (this.listening || !frappe.realtime || !frappe.realtime.on) return;
		this.listening = true;
		frappe.realtime.on("theme_manager_changed", () => this.refresh());
	}

	remove() {
		const style = document.getElementById(this.style_id);
		if (style) style.remove();
		this.pin_scheme(null);
		this.track_pointer(false);
	}

	// Frappe's light/dark base tokens must match the theme's palette, whatever mode the
	// user picked. Otherwise a light theme in dark mode shows light text on light surfaces.
	pin_scheme(scheme) {
		this.scheme = scheme;
		if (!scheme) {
			this.stop_watching();
			frappe.ui.set_theme && frappe.ui.set_theme(); // hand control back to Frappe
			return;
		}
		this.force_scheme();
		if (!this.observer) {
			// Frappe rewrites data-theme when the user switches mode. Pin it again.
			this.observer = new MutationObserver(() => this.force_scheme());
			this.observer.observe(document.documentElement, {
				attributes: true,
				attributeFilter: ["data-theme"],
			});
		}
	}

	// Spotlight needs the pointer position inside the card it is over. CSS reads --tm-x and --tm-y.
	track_pointer(on) {
		const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
		if (on && !reduce && !this.on_pointer) {
			this.on_pointer = (e) => {
				const card = e.target.closest && e.target.closest(".frappe-card, .widget, .btn");
				if (!card) return;
				const box = card.getBoundingClientRect();
				card.style.setProperty("--tm-x", `${e.clientX - box.left}px`);
				card.style.setProperty("--tm-y", `${e.clientY - box.top}px`);
			};
			document.addEventListener("pointermove", this.on_pointer, { passive: true });
		} else if ((!on || reduce) && this.on_pointer) {
			document.removeEventListener("pointermove", this.on_pointer);
			this.on_pointer = null;
		}
	}

	force_scheme() {
		const root = document.documentElement;
		if (this.scheme && root.getAttribute("data-theme") !== this.scheme) {
			root.setAttribute("data-theme", this.scheme);
		}
	}

	stop_watching() {
		if (this.observer) this.observer.disconnect();
		this.observer = null;
	}
};

// A small mock of the desk. It reads CSS variables set on its own root,
// so the live interface is never touched.
theme_manager.PreviewPane = class PreviewPane {
	constructor($parent) {
		this.request_id = 0;
		this.$root = $(this.template()).appendTo($parent).find(".tm-preview");
	}

	// `values` is a dict of theme fields. The server turns it into CSS variables.
	show(values) {
		const request_id = ++this.request_id;
		return frappe
			.xcall("theme_manager.api.preview_variables", { values: JSON.stringify(values) })
			.then((variables) => {
				if (request_id !== this.request_id) return;
				this.apply(variables);
				this.$root.attr("data-effect", values.animation_style || "");
			});
	}

	apply(variables) {
		const root = this.$root[0];
		root.removeAttribute("style");
		Object.entries(variables || {}).forEach(([name, value]) => root.style.setProperty(name, value));
		// Give the preview the same light/dark base as the theme, so Frappe's tokens match.
		const scheme = (variables || {})["color-scheme"];
		if (scheme) root.setAttribute("data-theme", scheme);
		else root.removeAttribute("data-theme");
	}

	template() {
		const icon = (path) =>
			`<svg class="tm-icon" viewBox="0 0 16 16" aria-hidden="true"><path d="${path}"/></svg>`;
		return `
			<div class="tm-preview-wrap">
				<div class="tm-preview">
					<div class="tm-nav">
						<span class="tm-brand">Acme Trading</span>
						<span class="tm-search">${__("Search")}</span>
						<span class="tm-avatar">AV</span>
					</div>
					<div class="tm-body">
						<div class="tm-side">
							<div class="tm-side-item tm-selected">${icon("M2 7l6-5 6 5v7H2z")}<span>${__("Home")}</span></div>
							<div class="tm-side-item">${icon("M2 4h12M2 8h12M2 12h8")}<span>${__("Selling")}</span></div>
							<div class="tm-side-item">${icon("M2 5l6-3 6 3v6l-6 3-6-3zM2 5l6 3 6-3M8 8v6")}<span>${__("Stock")}</span></div>
							<div class="tm-side-item">${icon("M3 13V8M8 13V3M13 13V6")}<span>${__("Reports")}</span></div>
						</div>
						<div class="tm-main">
							<div class="tm-title-row">
								<h4>${__("Sales Order")} SO-0042</h4>
								<span class="tm-chip tm-success">${__("Submitted")}</span>
							</div>
							<div class="tm-tabs">
								<span class="tm-tab tm-tab-active">${__("Details")}</span>
								<span class="tm-tab">${__("Items")}</span>
								<span class="tm-tab">${__("Connections")}</span>
							</div>
							<div class="tm-card">
								<div class="tm-fields">
									<div class="tm-field"><label>${__("Customer")}</label><div class="tm-input">Northwind Traders</div></div>
									<div class="tm-field"><label>${__("Delivery Date")}</label><div class="tm-input">14 Jan 2027</div></div>
								</div>
								<p class="tm-help">${__("Delivery is confirmed with the customer.")} <a class="tm-link">${__("View terms")}</a></p>
								<div class="tm-table">
									<div class="tm-tr tm-th"><span>${__("Item")}</span><span>${__("Qty")}</span><span>${__("Amount")}</span></div>
									<div class="tm-tr"><span>Steel Rod 12 mm</span><span>40</span><span>18,400</span></div>
									<div class="tm-tr tm-highlight"><span>Hex Bolt M10</span><span>250</span><span>6,250</span></div>
								</div>
								<div class="tm-actions">
									<span class="tm-btn tm-btn-primary">${__("Save")}</span>
									<span class="tm-btn">${__("Cancel")}</span>
									<span class="tm-btn tm-btn-disabled">${__("Print")}</span>
								</div>
								<div class="tm-chips">
									<span class="tm-chip tm-success">${__("Paid")}</span>
									<span class="tm-chip tm-warning">${__("Overdue")}</span>
									<span class="tm-chip tm-error">${__("Cancelled")}</span>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>`;
	}
};

theme_manager.loader = new theme_manager.ThemeLoader();
theme_manager.loader.render(frappe.boot && frappe.boot.theme_manager);
if (window.jQuery) jQuery(document).on("startup", () => theme_manager.loader.listen());

# Screenshots

Every image in this folder, and what it shows. All shots are 1440 by 900 pixels, taken from the Frappe 16 desk on a local site. The grids are 2 by 2 or 2 by 3 sheets made from the single images next to them.

The library shows 4 columns of cards in a window 1200 pixels or wider. The images in `pages/` and `themes/` were taken at 1440 pixels, so they show 4 columns.

## `pages/`: Theme Manager screens

| File | Shows |
| --- | --- |
| `01-library.png` | The theme library on Auriga IT 002 (Modern Dark), which is the applied theme: 13 cards in 4 columns. ERPNext Classic is the first card. The preview pane on the right shows the selected theme. |
| `02-library-preview.png` | A selected card (Auriga IT 005) with its preview and the **Apply to Me** and **Open** buttons. |
| `03-theme-general.png` | The General tab of a pre-built theme (Auriga IT 001). The form is read-only and a banner says to use **Save as New**. |
| `04-theme-colours.png` | The Colours tab of Auriga IT 002, on the Modern Dark desk: primary, background, content, form, header, sidebar, text, button, link, border and icon colors. |
| `05-theme-typography.png` | The Typography tab: font family, weight, line height and font sizes. |
| `06-theme-layout.png` | The Layout tab of Auriga IT 002, on the Modern Dark desk: sidebar, header height, spacing, radius, button shape, animation style and icon settings. |
| `07-theme-components.png` | The Components tab on a new, unsaved theme with three sample rows: Buttons, Navbar and Cards. |
| `08-theme-advanced.png` | The Advanced tab on a new, unsaved theme with sample Custom CSS and the Custom Font field. |
| `10-assignments.png` | The Theme Assignment list with two sample assignments: a user (Auriga IT 002) and a company, Anoop Exports (Auriga IT 003). |
| `11-assignment-form.png` | A saved Theme Assignment: assignment level, company, theme and status. |
| `12-theme-list.png` | The Theme list in the desk: 13 themes, with ERPNext Classic first. |

## `themes/`: the library with one theme applied

Six themes are shown. Each image shows the Theme Manager library with that theme applied to the user. The text under each name is the description on the library card.

| File | Theme | Description |
| --- | --- | --- |
| `01-modern-light.png` | Auriga IT 001 | Light desk with a white header and a blue accent |
| `02-modern-dark.png` | Auriga IT 002 | Dark navy desk with a soft blue accent |
| `03-professional-blue.png` | Auriga IT 003 | Light desk with a navy header and blue buttons |
| `09-microsoft-dynamics-dark.png` | Auriga IT 009 | Dark charcoal desk with a bright blue accent |
| `10-odoo.png` | Auriga IT 010 | Light desk with a plum header and a soft grey page |
| `12-sky-blue.png` | Auriga IT 012 | Light desk with a sky blue header and blue buttons |

## `real/`: real desk screens, light and dark

The `light-` files use Auriga IT 001. The `dark-` files use Auriga IT 002. The form, list and reports are for company Anoop Exports.

| File pair | Shows |
| --- | --- |
| `light-form.png`, `dark-form.png` | A Purchase Order form (PUR-ORD-2026-00198): items, taxes and totals. |
| `light-list.png`, `dark-list.png` | The Purchase Order list, filtered to Anoop Exports. The status label, the % Billed bar and the % Received bar show the status colors. |
| `light-report-view.png`, `dark-report-view.png` | The Purchase Order report view. |
| `light-report.png`, `dark-report.png` | The Purchase Order Analysis script report for Anoop Exports, 1 July to 9 December 2026, with its chart and two rows. |
| `light-system-settings.png`, `dark-system-settings.png` | Frappe System Settings, the Details tab. |
| `light-theme-manager-settings.png`, `dark-theme-manager-settings.png` | Theme Manager Settings. |
| `light-theme-assignments.png`, `dark-theme-assignments.png` | The Theme Assignment list with two sample assignments. |
| `light-assignment-form.png`, `dark-assignment-form.png` | A saved Theme Assignment form. |

## `compare/`: the same screen on several themes

Each `-compare.png` sheet puts the same record on several themes, with the theme name above each image. The single images use the number of the theme: `-002` is Auriga IT 002.

| Files | Shows | Themes |
| --- | --- | --- |
| `purchase-order-*` | Purchase Order PUR-ORD-2026-00198, company Anoop Exports | 002, 003, 009, 010 |
| `purchase-receipt-*` | Purchase Receipt PR-26-00134 | 002, 003, 009, 010 |
| `supplier-*` | Supplier master, Liya Exports, overview tab | 002, 003, 009, 010 |
| `buying-*` | The Buying module page with its charts, number cards and report links | 002, 003, 009, 010 |
| `selling-*` | The Selling module page | 002, 003, 009, 010 |
| `supplier-anoop-*` | Supplier Anoop Supplier, overview tab (`/desk/buying/supplier/Anoop Supplier#overview_tab`) | 001, 002, 003, 007, 009, 010 |
| `desk-home-*` | The desk home, the apps screen (`/desk`) | 001, 002, 003, 007, 009, 010 |

## `all-themes/`: real screens on 6 themes

The themes are Auriga IT 001, 002, 003, 009, 010 and 012 (Sky Blue). The files named `<screen>-all-themes.png` are 3 by 2 sheets with the theme name above each image. The single images are named `<screen>-NN.png`, where `NN` is the theme number: `01`, `02`, `03`, `09`, `10` or `12`.

| Screen | Shows |
| --- | --- |
| `purchase-order-form-*` | Purchase Order form. PUR-ORD-2026-00198: items, taxes and totals. |
| `purchase-order-list-*` | Purchase Order list. Filtered to Anoop Exports, with the status label and the billed and received bars. |
| `purchase-order-analysis-*` | Purchase Order Analysis report. Chart and rows for Anoop Exports, 1 July to 9 December 2026. |
| `general-ledger-*` | General Ledger report. Anoop Exports, July 2026: opening balance, four Purchase Receipt postings, total and closing rows. |
| `supplier-*` | Supplier master. Liya Exports, overview tab. |
| `buying-*` | Buying module page. Charts, number cards and report links. |
| `selling-*` | Selling module page. Charts, number cards and report links. |
| `desk-home-*` | Desk home. The apps screen. |

## How these were made

A headless Chromium browser logged in as a temporary user, applied one theme with **Apply to Me**, opened the page and saved a screenshot. The temporary user was deleted afterwards. The themes are in `theme_manager/presets.py` and `theme_manager/presets_enterprise.py`.

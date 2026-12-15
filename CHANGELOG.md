# Changelog

All notable changes to Theme Manager are listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- **Loader Style.** A new field on every theme: Ring, Dots, Pulse, Bars or Orbit. It changes the loading sign: the spinner in buttons, toasts and menus, the Please wait screen, and the progress bars. The sign uses the theme accent, follows the Animations setting and the browser reduce-motion setting, and holds still when motion is off. Each pre-built theme has one. The patch `set_loader_styles` fills blank values and never changes a choice you made.
- **Five new themes, AURI - 013 to 017.** Graphite Teal (light), a near-black graphite theme with a teal accent, Burgundy Ledger (light), Indigo Ink (light) and a warm black theme with a gold accent. Every text pair reaches AA contrast, including the hover and pressed button states. The patch `add_premium_themes` adds them to existing sites.

### Changed
- **Pre-built themes are named AURI - 001 to AURI - 012.** The names were Auriga IT 001 to 012. ERPNext Classic keeps its name. The theme codes, such as `modern_light`, do not change, so users, assignments and settings keep working. The patch `rename_themes_to_auri` renames the themes on existing sites and never touches your own themes. It runs on the next `bench migrate`.
- **The library shows 4 columns.** A window of 1200 pixels or wider shows 4 theme cards in a row, and the library pane is wider (60% of the page). Narrower windows fit as many cards as the space allows. Card descriptions are no longer cut at two lines.

### Added
- **No blank screenshots.** The report, the Theme Assignment list and form, and the Components and Advanced tabs now show sample data.
- **Theme Manager screenshots retaken** at the 4-column layout, with 12 themes.
- **Screenshot index.** `docs/screenshots/README.md` describes every image.
- **Apps screen icon.** The app now ships a Desktop Icon (`desktop_icon/theme_manager.json`). Sites that draw the apps screen from Desktop Icon records showed no Theme Manager icon without it. It appears after the next `bench migrate`.
- **Supplier overview and desk home on six themes.** Screenshots of the Anoop Supplier overview tab and `/desk` on Auriga IT 001, 002, 003, 007, 009 and 010.
- **Open tabs update by themselves.** When a theme, an assignment, a setting or a personal choice changes, the server sends a realtime event and every affected open tab loads its theme again. Nobody reloads. Saving a theme also refreshes your own tab. Checked with two browser sessions: one session changed the theme and the other restyled at once.
- **Same screen on four themes.** Purchase Order, Purchase Receipt, Supplier, Buying and Selling, each with the same record on Auriga IT 002, 003, 009 and 010.
- **Real desk screenshots** of a form, a report, a list, System Settings, Theme Manager Settings and Theme Assignment, each in a light and a dark theme.
- **Status dots and progress bars on dark themes.** Frappe drew the status dot with a dark tint and the empty progress bar with a fixed gray, so both nearly vanished on the Purchase Order list and other lists. Dark themes now use the bright status colors and a visible track.
- **Documentation.** User Guide (Markdown and PDF), screenshots, decisions, test cases and release notes in `docs/`.

### Fixed
- **Theme needed a hard refresh after Apply to Everyone.** The loader and the preview styles were plain files, and the browser kept an old copy because their URL only changed on `bench build`. They now ship as hashed Frappe bundles (`theme_manager.bundle.js` and `theme_manager.bundle.css`), so a changed file always loads. A test checks that applying to everyone sends the realtime event to every open tab.
- **Pill text below AA on light themes.** Frappe's blue, cyan, light-blue and amber status labels had a text contrast of 3.5 to 4.4. They are now above 4.5.

### Removed
- **Auriga IT 012 to 015** (Periwinkle, Dusty Violet, Steel Blue and Deep Teal). The patch `remove_colour_themes` deletes them and moves their users, assignments and the organization default to Modern Light or Modern Dark.

### Changed
- **Plain theme descriptions.** The library card text is one short line, such as "Light desk with a navy header and blue buttons". The style name is no longer in it. The patch `rewrite_theme_descriptions` updates existing sites and never touches your own themes.
- **Standard Frappe permissions only.** The app no longer checks role names. Whoever can read themes can apply one to themselves. Whoever can create themes can also apply one to everyone. A new theme starts Active, so its owner can apply it at once. The rule that only an administrator may activate a theme is removed.
- **ERPNext Classic is always first.** The library sorted by name, which put "Auriga IT" before "ERPNext". The Theme list in the desk sorted by last modified. Both now lead with Classic, then the others in order. In the desk list, a theme you make goes to the end.

## [0.0.1] - 2026-12

Tested with Frappe 16.60 and ERPNext 16.

### Added
- **Create button follows the theme.** Frappe 16 draws Create and Save as solid `es-button` components. They now use the Button Colour of the theme, with readable text and hover and press states. Delete buttons keep their red.
- **Icon styling.** Icon Colour, Active Icon Colour, Icon Size and Icon Weight. Each icon color must reach a contrast of 3 to 1 on its surface, or the app skips it there.
- **Six animation styles.** Aurora, Shimmer, Ripple, Slide Reveal, Soft Pulse and Glide. There are now 12 styles.
- **Enterprise-style themes.** SAP Fiori Horizon and Evening, Microsoft Dynamics and Dynamics Dark, Odoo and Odoo Dark. They are original palettes and use no brand assets.
- **App icon** on the apps screen.
- **Naming.** ERPNext Classic keeps its name. The other pre-built themes are Auriga IT 001 to Auriga IT 011. The description is one short line about the colors.
- **Link fields only pick a theme.** The "Create a new Theme" option no longer shows. User Theme Preference has no New button.
- First release of the theme library, theme form, preview, assignments, personal choice, settings, roles, Custom CSS and custom fonts.

### Changed
- **High Contrast theme removed.** A patch deletes it when nobody uses it.

### Fixed
- **Cards moved at rest.** A hover rule on a list of selectors added `:hover` to the last selector only. Hover effects now apply on hover only, and a test guards this.
- **Invisible plus and arrow on the Create button.** The icon color followed the page, not the button. Icons on solid buttons now keep the button text color.
- **Selected sidebar row hard to see.** On a dark sidebar with white cards, the selected row was white on white. The CSS builder now adds a tint.
- **Muted sidebar and header text failed contrast.** The faded text is now checked against AA (4.5 to 1).

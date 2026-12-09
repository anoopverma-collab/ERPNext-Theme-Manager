# Theme Manager

Theme Manager lets administrators and users choose, design, preview and apply ERPNext themes without code. It is an independent Frappe app. It does not change ERPNext or Frappe files.

## Documentation

| File | Content |
| --- | --- |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) and [docs/Theme_Manager_User_Guide.pdf](docs/Theme_Manager_User_Guide.pdf) | How to choose, make and manage themes |
| [docs/TEST_CASES.md](docs/TEST_CASES.md) | Functional test cases and the tests that cover them |
| [DECISIONS.md](DECISIONS.md) | Why the app works as it does |

## Screenshots

Every image and what it shows is listed in [docs/screenshots/README.md](docs/screenshots/README.md).

### Theme library
ERPNext Classic is always first. Select a card to see a preview.

![Theme library](docs/screenshots/pages/01-library.png)

### Theme form
Each theme has tabs for colors, typography, layout, components and advanced settings.

![Colours tab](docs/screenshots/pages/04-theme-colours.png)

![Layout tab](docs/screenshots/pages/06-theme-layout.png)

### Real desk screens
These shots come from the local site. Each page is shown with a light and a dark theme.

| Purchase Order form | Report |
| --- | --- |
| ![Form](docs/screenshots/real/light-form.png) | ![Report](docs/screenshots/real/dark-report.png) |

| Theme Manager Settings | Theme Assignment |
| --- | --- |
| ![Settings](docs/screenshots/real/light-theme-manager-settings.png) | ![Assignment](docs/screenshots/real/dark-assignment-form.png) |

### Real desk screens on 3 themes
Each sheet shows one real screen on Auriga IT 001 (Modern Light), 002 (Modern Dark) and 012 (Sky Blue). The data is the same on every theme. The form, list and reports are for company Anoop Exports.

**Purchase Order form.** PUR-ORD-2026-00198: items, taxes and totals.

![Purchase Order form on 3 themes](docs/screenshots/all-themes/purchase-order-form-all-themes.png)

**Purchase Order list.** Filtered to Anoop Exports, with the status label and the billed and received bars.

![Purchase Order list on 3 themes](docs/screenshots/all-themes/purchase-order-list-all-themes.png)

**General Ledger report.** Anoop Exports, July 2026: opening balance, four Purchase Receipt postings, total and closing rows.

![General Ledger report on 3 themes](docs/screenshots/all-themes/general-ledger-all-themes.png)

**Buying module page.** Charts, number cards and report links.

![Buying module page on 3 themes](docs/screenshots/all-themes/buying-all-themes.png)

### Same screen, four themes
The same Purchase Order on Auriga IT 002, 003, 009 and 010. More screens are in `docs/screenshots/compare/`.

![Purchase Order on four themes](docs/screenshots/compare/purchase-order-compare.png)

### Themes
Each shot shows the library with one theme applied. All 6 are in `docs/screenshots/themes/`.

| Auriga IT 002 | Auriga IT 010 | Auriga IT 012 (Sky Blue) |
| --- | --- | --- |
| ![002](docs/screenshots/themes/02-modern-dark.png) | ![010](docs/screenshots/themes/10-odoo.png) | ![012](docs/screenshots/themes/12-sky-blue.png) |


## Requirements

- Frappe 16 or later. The installer stops on an older version.
- ERPNext. A Theme Assignment can link to a Company.

## Install

1. Run `bench get-app` or place the app in `apps/`.
2. Run `bench --site <site> install-app theme_manager`.
3. Run `bench --site <site> migrate`.

The installer creates the roles Theme Administrator and Theme Designer. It also creates thirteen pre-built themes. ERPNext Classic keeps its name. The other twelve are named Auriga IT 001 to Auriga IT 012. In this order, they are: Modern Light, Modern Dark, Professional Blue, Professional Green, Minimal Grey, SAP Fiori Horizon, SAP Fiori Evening, Microsoft Dynamics, Microsoft Dynamics Dark, Odoo, Odoo Dark and Sky Blue. Six of them are original palettes in the style of SAP Fiori, Microsoft Dynamics and Odoo. They use no logos or brand assets.

## Use

Open `/desk/theme-manager`. Select a theme to see a preview. The preview never changes the live desk. Saving a theme does not apply it. Select Apply to Me to use a theme.

To make a new theme, select New Theme. Choose a Base Theme to copy its look. The base theme stays unchanged. Use Save as New on a theme to make a copy.

Make a new theme only in the Theme form. Link fields for a theme, such as Default Theme, only pick an existing theme. They do not offer "Create a new Theme". Preferences are made by the app, so User Theme Preference has no New button.

## Make your own theme

You can make your own theme without code. You need Create permission on Theme.

1. Open `/desk/theme-manager` and select **New Theme**.
2. Enter a **Theme Name**. Choose a **Base Theme** to copy its look. The base theme stays unchanged.
3. Change the values on the tabs below. The live preview shows each change.
4. Select **Save**. A new theme starts Active.
5. Select the theme card, then select **Apply to Me**. Select **Apply to Everyone** to make it the organization default.

| Tab | What you set |
| --- | --- |
| General | Name, code, description, type (Light, Dark or Custom) and status |
| Colours | Primary, page, content, form, header, sidebar, text, button, link, border and highlight colors, and the icon colors |
| Typography | Font family, weight, line height and font sizes. A custom font needs the Advanced tab. |
| Layout | Sidebar visibility and width, header height, spacing, radius, button shape, animation style, icon size and icon weight |
| Components | Colors and radius for one part of the desk at a time, such as Buttons, Cards or Tabs |
| Advanced | Custom CSS and Custom Font. Only System Manager and Theme Administrator can edit them. |

To copy a theme, open it and select **Save as New**. The 13 pre-built themes are locked, so copy one to change it. The app picks readable text for the header, the sidebar and buttons, and checks icon colors for contrast. It does not check the Form Background, so choose a color that works with the Text Colour.

The full steps are in [User Guide, Part 3](docs/USER_GUIDE.md). Part 4 explains the 12 animation styles.

## Which theme a user sees

Theme Manager picks the first Active theme in this order:

1. The personal choice of the user. This needs Allow User Customization.
2. The Theme Assignment for the user.
3. The Theme Assignment for the Company of the user.
4. The organization default in Theme Manager Settings.

If none applies, the user sees standard ERPNext. ERPNext Classic overrides nothing. A blank field in any theme also keeps the standard ERPNext value.

## DocTypes

| DocType | Kind | What it holds | Who makes records |
| --- | --- | --- | --- |
| **Theme** | List | One theme: colors, fonts, layout, animation, icons, component styles, Custom CSS and Custom Font. The record name is the theme code, such as `modern_dark`. | The 13 pre-built themes come with the app. Users with Create permission on Theme make the others. |
| **Theme Component** | Child table of Theme | One row for each desk part that a theme styles on the Components tab, such as Buttons or Cards. It has no list or page of its own. | Made inside the Theme form. |
| **Theme Manager Settings** | Single (one record) | The switches for the whole site: Enable Theme Manager, Allow User Customization, Allow Theme Creation, Allow Theme Editing, Allow Duplication, Allow Custom CSS, Allow Upload, Allow Custom Fonts and Allow Animations. It also holds the organization default theme. | System Manager. **Apply to Everyone** sets the default. |
| **Theme Assignment** | List | One rule: a theme for one user or for one company. It applies when the user has not chosen a theme. | System Manager and Theme Administrator. |
| **User Theme Preference** | List, one record for each user | The personal choice of a user. It is named by the user. | The app only. **Apply to Me** saves it and **Reset My Theme** deletes it. It has no New button. |

The Theme Manager library at `/desk/theme-manager` is a page, not a DocType. It lists the themes, shows a preview and holds the Apply buttons.

Each DocType holds a different kind of data: the themes, the site switches, the rules for who gets which theme, and the personal choices. The Theme Component rows are part of a theme. Theme Manager picks the theme for a user in this order: personal choice, user assignment, company assignment, organization default.

## Roles

The app has no rules of its own about roles. It uses the standard Frappe DocType permissions. Change them in the Role Permission Manager.

| Role | DocType permissions on Theme |
| --- | --- |
| System Manager | Read, write, create, delete. Also Theme Manager Settings. |
| Theme Administrator | Read, write, create. Also Theme Assignment. |
| Theme Designer | Read, create, and write for own themes |
| All users | Read |

Anyone who can read themes can apply a theme to themselves. Anyone who can create themes can also apply a theme to everyone. A new theme starts Active.

Theme Administrator cannot delete themes by default.

## Settings

Open Theme Manager Settings. Each switch applies to everyone except where noted.

- **Enable Theme Manager**: turns all themes off when cleared.
- **Allow User Customization**: lets users choose a personal theme.
- **Allow Theme Creation**, **Allow Theme Editing**, **Allow Duplication**: control those actions for non-pre-built themes.
- **Allow Custom CSS**: use the Custom CSS field of a theme.
- **Allow Upload** and **Allow Custom Fonts**: both are needed to use a custom font.

## Form background

Content Background colors cards, forms and dialogs together. Set Form Background on the Colours tab to color the form body on its own. The tabs bar keeps the Content Background, so the tabs stand out. Leave Form Background empty to use Content Background for the body. The app does not check the contrast of text on a Form Background, so choose a color that works with the Text Colour.

## Animation styles

Set Animation Style on the Layout tab of a theme. The effects apply to the navbar, sidebar, buttons, tabs, cards and dialogs. Forms, lists and reports stay calm.

| Style | Effect |
| --- | --- |
| Neon Wave | Glowing edges and a slow wave line on the navbar |
| Spotlight | A soft light follows the pointer over cards and buttons |
| Floating Button | Buttons lift on hover. The main action floats. |
| Liquid Glass | Translucent, blurred surfaces over soft color pools |
| Dark Neon Lens | Neon glow on focus and hover. The main action pulses. Best on dark themes. |
| Bounce | Spring motion on buttons, tabs and cards |
| Aurora | Faint color bands drift across the navbar. A soft tint sits at the top of the sidebar. |
| Shimmer | A light sweep crosses the main button and cards on hover |
| Ripple | A ring spreads from the center of a button or tab when you click it |
| Slide Reveal | The page fades in. Cards and dialogs slide up one after another. |
| Soft Pulse | The main action and the unread badge glow slowly, like breathing |
| Glide | The tab underline grows on hover. Sidebar items and buttons slide a little. |

Each style uses the Primary Colour of the theme. Motion stops when the browser asks to reduce motion. Clear Allow Animations in Theme Manager Settings to turn every style off.

The pre-built themes use these styles: Modern Light uses Liquid Glass, Modern Dark uses Dark Neon Lens, Professional Blue uses Floating Button, Professional Green uses Spotlight and Minimal Grey uses Bounce. SAP Fiori Horizon uses Floating Button. Microsoft Dynamics uses Slide Reveal. SAP Fiori Evening uses Aurora. Odoo Dark uses Dark Neon Lens. Microsoft Dynamics Dark uses Spotlight. Odoo uses Bounce. Sky Blue uses Glide. Shimmer, Ripple and Soft Pulse are available for your own themes. ERPNext Classic has none. Liquid Glass needs a light header, because the glass lowers the contrast of header text.

## Icons

Four fields on a theme style the desk icons. Set Icon Colour and Active Icon Colour on the Colours tab. Set Icon Size and Icon Weight on the Layout tab.

| Field | Effect |
| --- | --- |
| Icon Colour | Icons in the navbar, sidebar and page. Blank follows the text colour. |
| Active Icon Colour | The icon of the selected sidebar item and the active tab. Blank uses the Primary Colour. |
| Icon Size | Small or Large scales every icon. Default keeps the standard size. |
| Icon Weight | Thin or Bold changes the stroke. Normal keeps the standard weight. |

The app checks each icon color against the surface it sits on. A color needs a contrast of 3 to 1. If a color fails on one surface, the app skips it there only. For example, a dark icon color is skipped on a navy header and still used on a pale sidebar. Icons on the main button keep the button text color.

When a theme has an animation style, icons grow a little on hover. Dark Neon Lens and Neon Wave also add a soft glow to the active sidebar icon. Motion stops when the browser asks to reduce motion. The styles cover the icons that Frappe draws. They do not change emoji or images.

## Component styles

The Components tab of a theme styles one part of the desk at a time: Navbar, Sidebar, Buttons, Primary Buttons, Forms, Inputs, Tables, Cards, Dialogs, Tabs, Workspace and Dashboard. Set the background, text, border and radius. Buttons, Inputs, Tables, Tabs and Dashboard also take hover or active colors. Component styles apply on top of the palette. The preview does not show them.

## Custom CSS and fonts

Only System Manager and Theme Administrator can edit Custom CSS and Custom Font. The app rejects `@import`, `javascript:`, `expression(`, `<` and `>` in Custom CSS.

A custom font must be:

- a `.woff2`, `.woff`, `.ttf` or `.otf` file,
- public,
- 2 MB or smaller,
- named with letters, digits, `-`, `_` and `.` only.

Set Font Family to Custom Font to use it.

## Change history

Theme, Theme Assignment, User Theme Preference and Theme Manager Settings keep a version history. Open the timeline of a record to see who changed what.

## Tests

Run all tests with `bench --site <site> run-tests --app theme_manager`.

## UAT checklist

Use a light theme and a dark theme. Run each check with the desk in Light mode and in Dark mode.

| ID | Check | Expected result | Automated test |
| --- | --- | --- | --- |
| AT-001 | Open `/desk/theme-manager` | Available themes show | Manual |
| AT-002 | Select a pre-built theme | A preview shows | Manual |
| AT-003 | Select Apply to Me | The desk changes without a reload | `test_apply_and_reset_user_theme` |
| AT-004 | Create a new theme | The theme saves | `test_designer_can_create_a_draft` |
| AT-005 | Change Primary Colour | The preview changes | Manual |
| AT-006 | Hide the sidebar | The sidebar changes in the preview and after Apply | `test_hidden_sidebar_adds_rule` |
| AT-007 | Change Font Family | The font changes | `test_font_is_ignored_unless_allowed` |
| AT-008 | Save a modified theme | The changes stay | Manual |
| AT-009 | Save as New | A separate theme exists. The original is unchanged. | `test_duplicate_leaves_source_unchanged` |
| AT-010 | Set the organization theme | Users without a choice see it | `test_theme_administrator_can_set_the_organization_theme` |
| AT-011 | Choose a personal theme | The choice stays | `test_plain_user_can_apply_a_personal_theme` |
| AT-012 | Log out and log in | The theme stays | Manual |
| AT-013 | Reset the theme | The default look returns | `test_apply_and_reset_user_theme` |
| AT-014 | Clear Enable Theme Manager | Standard ERPNext returns | `test_disabled_manager_restores_standard_look` |

## Limits

- A theme applies to the desk. It does not change the website, the login page or print formats.
- Hiding the sidebar can leave an empty area on some pages.
- The preview does not show component styles or custom fonts.

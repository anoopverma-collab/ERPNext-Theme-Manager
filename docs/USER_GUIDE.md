# Theme Manager User Guide

Theme Manager changes the look of the ERPNext desk. You choose a theme, and the desk changes at once. This guide shows how to choose, make and manage themes.

## Who should read what

| You are | Read |
| --- | --- |
| A desk user | Parts 1 and 2 |
| A Theme Designer | Parts 1 to 4 |
| A Theme Administrator or System Manager | All parts |

## Conventions used

- **Bold** is a button, tab or field name on the screen.
- A path such as Theme Manager > Settings means: open Theme Manager, then open Settings.
- All screenshots use the test site `standard-v16.local` and sample data.

---

## Part 1. Choose a theme

### 1.1 Open Theme Manager

1. Open the apps screen and select **Theme Manager**. You can also open `/desk/theme-manager`.
2. Read the cards on the left. Each card shows the colors of one theme.

ERPNext Classic is always the first card. It is the standard ERPNext look. The other 17 themes are named AURI - 001 to AURI - 017.

![The theme library](screenshots/pages/01-library.png)

### 1.2 Preview a theme

1. Select a card.
2. Read the preview on the right. It shows a sample desk with the colors of the theme.

The preview never changes your live desk.

![A selected theme with its preview](screenshots/pages/02-library-preview.png)

### 1.3 Apply a theme to yourself

1. Select a card.
2. Select **Apply to Me**.

The desk changes without a reload. The choice stays after you log out. This needs **Allow User Customization** in Theme Manager Settings.

### 1.4 Go back to the standard look

1. Select the **ERPNext Classic** card.
2. Select **Apply to Me**.

ERPNext Classic overrides nothing.

### 1.5 The pre-built themes

| Name | Style | Type | Animation | Loader |
| --- | --- | --- | --- | --- |
| ERPNext Classic | Standard ERPNext | Light | None | None |
| AURI - 001 | Modern Light | Light | Liquid Glass | Ring |
| AURI - 002 | Modern Dark | Dark | Dark Neon Lens | Orbit |
| AURI - 003 | Professional Blue | Light | Floating Button | Ring |
| AURI - 004 | Professional Green | Light | Spotlight | Dots |
| AURI - 005 | Minimal Grey | Light | Bounce | Bars |
| AURI - 006 | SAP Fiori Horizon | Light | Floating Button | Bars |
| AURI - 007 | SAP Fiori Evening | Dark | Aurora | Orbit |
| AURI - 008 | Microsoft Dynamics | Light | Slide Reveal | Dots |
| AURI - 009 | Microsoft Dynamics Dark | Dark | Spotlight | Pulse |
| AURI - 010 | Odoo | Light | Bounce | Pulse |
| AURI - 011 | Odoo Dark | Dark | Dark Neon Lens | Orbit |
| AURI - 012 | Sky Blue | Light | Glide | Dots |
| AURI - 013 | Graphite Teal | Light | Glide | Ring |
| AURI - 014 | Midnight Graphite | Dark | Dark Neon Lens | Orbit |
| AURI - 015 | Burgundy Ledger | Light | Glide | Bars |
| AURI - 016 | Indigo Ink | Light | Glide | Dots |
| AURI - 017 | Obsidian Gold | Dark | Dark Neon Lens | Pulse |

The SAP, Microsoft Dynamics and Odoo themes are original palettes in a similar style. They use no logos or brand assets.

Six themes on the same page are in `docs/screenshots/themes/`.

| AURI - 001 | AURI - 002 | AURI - 003 |
| --- | --- | --- |
| ![001](screenshots/themes/01-modern-light.png) | ![002](screenshots/themes/02-modern-dark.png) | ![003](screenshots/themes/03-professional-blue.png) |

| AURI - 009 | AURI - 010 | AURI - 012 (Sky Blue) |
| --- | --- | --- |
| ![009](screenshots/themes/09-microsoft-dynamics-dark.png) | ![010](screenshots/themes/10-odoo.png) | ![012](screenshots/themes/12-sky-blue.png) |

---

## Part 2. Which theme a user sees

Theme Manager picks the first Active theme in this order:

1. The personal choice of the user.
2. The Theme Assignment for the user.
3. The Theme Assignment for the Company of the user.
4. The organization default in Theme Manager Settings.

If none applies, the user sees standard ERPNext.

A blank field in a theme keeps the standard ERPNext value for that field.

---

## Part 3. Make your own theme

### 3.1 Create a theme

1. Open Theme Manager.
2. Select **New Theme**.
3. Enter a **Theme Name**.
4. Select a **Base Theme**. The new theme copies its look. The base theme stays unchanged.
5. Select **Save**.

Saving a theme does not apply it. Select **Apply to Me** to use it.

To copy a theme, open it and select **Save as New**. Pre-built themes are locked. You cannot edit or delete them.

Make a new theme only in the Theme form. A link field for a theme, such as **Default Theme**, offers existing themes only.

### 3.2 General tab

Set the theme name, the theme code, the description, the theme type (Light, Dark or Custom), the base theme and the status. A new theme starts Active.

| Status | Meaning |
| --- | --- |
| Draft | Only the owner and users who can edit all themes see the theme. Nobody can apply it. |
| Active | Everyone can see and apply the theme. |
| Inactive | Nobody can apply the theme. |

### 3.3 Colours tab

Set the primary and secondary colors, the page background (**Background Colour**), the **Content Background**, the **Form Background**, the header, the sidebar, the text, the secondary text, the button, the link, the border and the highlight. Set the success, warning and error colors, and the two icon colors, here also.

- **Content Background** colors cards, forms and dialogs together.
- **Form Background** colors the form body only. The tabs bar keeps the content color. Leave it blank to use the content color.
- The app picks readable text for the header, the sidebar and buttons. A custom theme with a low-contrast color still gets readable text on these parts.

The app does not check the contrast of text on a **Form Background**. Choose a color that works with the **Text Colour**.

### 3.4 Typography tab

Set the font family, the font weight, the line height and four font sizes: general, heading, body and label. To use your own font, upload it on the Advanced tab and set **Font Family** to **Custom Font**. See section 5.6.

### 3.5 Layout tab

| Field | Effect |
| --- | --- |
| Sidebar Visibility | Clear it to hide the sidebar. |
| Sidebar Width | Width in pixels. 0 keeps the standard value. |
| Header Height | Height in pixels. 0 keeps the standard value. |
| Content Spacing | Space between blocks, in pixels. 0 keeps the standard value. |
| Border Radius | Corner radius, in pixels. 0 keeps the standard value. |
| Button Shape | Square, Rounded or Pill. |
| Animation Style | See part 4. |
| Loader Style | See part 4. |
| Icon Size | Default, Small or Large. |
| Icon Weight | Normal, Thin or Bold. |

Hiding the sidebar can leave an empty area on some pages.

### 3.6 Components tab

Style one part of the desk at a time: Navbar, Sidebar, Buttons, Primary Buttons, Forms, Inputs, Tables, Cards, Dialogs, Tabs, Workspace and Dashboard.

1. Select **Add row**.
2. Select a **Component**.
3. Set the background, text, border and radius.

Buttons, Inputs, Tables, Tabs and Dashboard also take hover or active colors. Component styles apply on top of the palette. The preview does not show them.

The Components and Advanced tabs are hidden on a locked, pre-built theme. They show on a theme that you can edit.

### 3.7 Advanced tab

Use **Custom CSS** for rules that the other fields cannot make. Use **Custom Font** to upload a font file. Only System Manager and Theme Administrator can edit them. This needs **Allow Custom CSS** in Theme Manager Settings.

The app rejects `@import`, `javascript:`, `expression(`, `<` and `>`.

### 3.8 Icons

| Field | Effect |
| --- | --- |
| Icon Colour | Icons in the navbar, sidebar and page. Blank follows the text color. |
| Active Icon Colour | The icon of the selected sidebar item and the active tab. Blank uses the primary color. |
| Icon Size | Small or Large scales every icon. |
| Icon Weight | Thin or Bold changes the stroke. |

Each icon color must have a contrast of 3 to 1 against its surface. If a color fails on one surface, the app skips it there only. Icons on the main button keep the button text color.

---

## Part 4. Animation and loader styles

Set **Animation Style** on the Layout tab. The effects apply to the navbar, sidebar, buttons, tabs, cards and dialogs. Forms, lists and reports stay calm.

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

Each style uses the primary color of the theme. Motion stops when the browser asks to reduce motion. Liquid Glass needs a light header.

### Loader styles

Set **Loader Style** on the Layout tab. It changes the loading sign: the spinner in buttons, toasts and menus, the **Please wait** screen, and the progress bars. The sign uses the theme accent. It follows the Animations setting and the browser reduce-motion setting. When motion is off, the sign keeps its shape and holds still.

| Style | Looks like |
| --- | --- |
| Ring | A thin ring with a turning arc |
| Dots | Three dots that grow in turn |
| Pulse | A solid dot that swells and fades |
| Bars | Three bars that rise in turn |
| Orbit | A dot that circles a faint ring |

A blank value keeps the standard Frappe spinner. ERPNext Classic has no loader style.

| Ring | Orbit | Dots |
| --- | --- | --- |
| ![Ring](screenshots/loaders/ring.png) | ![Orbit](screenshots/loaders/orbit.png) | ![Dots](screenshots/loaders/dots.png) |

| Bars | Pulse |
| --- | --- |
| ![Bars](screenshots/loaders/bars.png) | ![Pulse](screenshots/loaders/pulse.png) |

---

## Part 5. Administer Theme Manager

### 5.1 Settings

Open Theme Manager > Theme Manager Settings.

| Setting | Effect |
| --- | --- |
| Enable Theme Manager | Clear it to restore standard ERPNext for everyone. |
| Default Theme | The organization theme. Set it from Theme Manager > **Apply to Everyone**. |
| Allow User Customization | Lets users choose a personal theme. |
| Allow Theme Creation | Lets users make themes. |
| Allow Theme Editing | Lets users edit their themes. |
| Allow Duplication | Lets users copy themes. |
| Allow Upload | Needed for custom fonts. |
| Allow Custom CSS | Use the Custom CSS field of a theme. |
| Allow Custom Fonts | Needed for custom fonts. |
| Allow Animations | Clear it to turn every animation style off. |

### 5.2 Set the theme for the whole organization

1. Open Theme Manager.
2. Select a card.
3. Select **Apply to Everyone**.

Users without a personal choice or an assignment now see this theme. Users who chose their own theme keep it. Your own desk does not change if you also chose a theme for yourself.

### 5.3 Assign a theme to a user or a company

1. Open Theme Manager > Theme Assignment.
2. Select **Add Theme Assignment**.
3. Select the **Assignment Level**: User or Company. Select the user or the company, and the **Theme**.
4. Select **Save**.

### 5.4 Roles

The app has no rules of its own about roles. It uses the standard Frappe DocType permissions. Change them in the Role Permission Manager.

| Role | DocType permissions on Theme |
| --- | --- |
| System Manager | Read, write, create, delete. Also Theme Manager Settings. |
| Theme Administrator | Read, write, create. Also Theme Assignment. |
| Theme Designer | Read, create, and write for own themes |
| All users | Read |

Anyone who can read themes can apply a theme to themselves. Anyone who can create themes can also apply a theme to everyone. A new theme starts Active.

Theme Administrator cannot delete themes by default.

### 5.5 What each DocType is for

| DocType | Kind | What it holds | Who makes records |
| --- | --- | --- | --- |
| **Theme** | List | One theme: colors, fonts, layout, animation, icons, component styles, Custom CSS and Custom Font. The record name is the theme code, such as `modern_dark`. | The 18 pre-built themes come with the app. Users with Create permission on Theme make the others. |
| **Theme Component** | Child table of Theme | One row for each desk part that a theme styles on the Components tab, such as Buttons or Cards. It has no list or page of its own. | Made inside the Theme form. |
| **Theme Manager Settings** | Single (one record) | The switches for the whole site: Enable Theme Manager, Allow User Customization, Allow Theme Creation, Allow Theme Editing, Allow Duplication, Allow Custom CSS, Allow Upload, Allow Custom Fonts and Allow Animations. It also holds the organization default theme. | System Manager. **Apply to Everyone** sets the default. |
| **Theme Assignment** | List | One rule: a theme for one user or for one company. It applies when the user has not chosen a theme. | System Manager and Theme Administrator. |
| **User Theme Preference** | List, one record for each user | The personal choice of a user. It is named by the user. | The app only. **Apply to Me** saves it and **Reset My Theme** deletes it. It has no New button. |

The Theme Manager library at `/desk/theme-manager` is a page, not a DocType. It lists the themes, shows a preview and holds the Apply buttons.

Each DocType holds a different kind of data: the themes, the site switches, the rules for who gets which theme, and the personal choices. The Theme Component rows are part of a theme. Theme Manager picks the theme for a user in this order: personal choice, user assignment, company assignment, organization default.

### 5.6 Custom fonts

A custom font must be:

- a `.woff2`, `.woff`, `.ttf` or `.otf` file,
- public,
- 2 MB or smaller,
- named with letters, digits, `-`, `_` and `.` only.

Set **Font Family** to **Custom Font** to use it.

### 5.7 Change history

Theme, Theme Assignment, User Theme Preference and Theme Manager Settings keep a version history. Open the timeline of a record to see who changed what.

---

## Part 6. Problems and answers

| Problem | Answer |
| --- | --- |
| The desk did not change after I applied a theme. | Open tabs update by themselves. If one does not, reload it. After an app update, hard-refresh once with Ctrl+Shift+R. |
| I cannot apply a theme. | Check that the theme is Active and that **Allow User Customization** is set. |
| I see **Apply to Me** only. | You cannot create themes. Only users with Create permission on Theme see **Apply to Everyone**. |
| A color looks different from my setting. | The app skips an icon or text color that fails the contrast check on one surface. |
| The Components tab is missing. | The theme is a locked, pre-built theme. Use **Save as New** and open the copy. |
| The animation does not move. | The browser asks to reduce motion, or **Allow Animations** is cleared. |
| The theme does not show on the login page. | A theme applies to the desk only. It does not change the website, the login page or print formats. |

## Part 7. How the desk looks with a theme

These screens come from the local site. Each is shown with a light theme (AURI - 001) and a dark theme (AURI - 002).

### 7.1 A form

![Purchase Order form, light](screenshots/real/light-form.png)

![Purchase Order form, dark](screenshots/real/dark-form.png)

### 7.2 A list and a report

![Purchase Order list, light](screenshots/real/light-list.png)

![Purchase Order list, dark](screenshots/real/dark-list.png)

![Report view, light](screenshots/real/light-report-view.png)

**General Ledger report.** A report with many rows, for the demo company Auriga Demo (Demo), 1 January to 30 September 2026.

*Theme 1: AURI - 001 (Modern Light)*

![General Ledger on Theme 1, AURI - 001](screenshots/real/report-theme-1.png)

*Theme 2: AURI - 002 (Modern Dark)*

![General Ledger on Theme 2, AURI - 002](screenshots/real/report-theme-2.png)

### 7.3 System Settings

![System Settings, light](screenshots/real/light-system-settings.png)

![System Settings, dark](screenshots/real/dark-system-settings.png)

### 7.4 The same screen on four themes

Each image shows one record on four themes: AURI - 002, 003, 009 and 010. The data is the same in all four. Only the theme changes.

**Purchase Order** (PUR-ORD-2026-00198, company Anoop Exports)

![Purchase Order on four themes](screenshots/compare/purchase-order-compare.png)

**Purchase Receipt** (PR-26-00134)

![Purchase Receipt on four themes](screenshots/compare/purchase-receipt-compare.png)

**Supplier master** (Liya Exports)

![Supplier on four themes](screenshots/compare/supplier-compare.png)

**Buying module**

![Buying on four themes](screenshots/compare/buying-compare.png)

**Selling module**

![Selling on four themes](screenshots/compare/selling-compare.png)

### 7.5 Supplier overview and the desk home

The Supplier overview tab (`/desk/buying/supplier/Anoop Supplier#overview_tab`) and the desk home (`/desk`) on six themes: 001, 002, 003, 007, 009 and 010.

![Anoop Supplier, overview tab, on six themes](screenshots/compare/supplier-anoop-compare.png)

![Desk home on six themes](screenshots/compare/desk-home-compare.png)

### 7.6 Real screens on 3 themes

Each sheet shows one real screen on AURI - 001 (Modern Light), 002 (Modern Dark) and 012 (Sky Blue). The data is the same on every theme.

**Purchase Order form.** PUR-ORD-2026-00198: items, taxes and totals.

![Purchase Order form on 3 themes](screenshots/all-themes/purchase-order-form-all-themes.png)

**Purchase Order list.** Filtered to Anoop Exports, with the status label and the billed and received bars.

![Purchase Order list on 3 themes](screenshots/all-themes/purchase-order-list-all-themes.png)

**General Ledger report.** Anoop Exports, July 2026: opening balance, four Purchase Receipt postings, total and closing rows.

![General Ledger report on 3 themes](screenshots/all-themes/general-ledger-all-themes.png)

**Buying module page.** Charts, number cards and report links.

![Buying module page on 3 themes](screenshots/all-themes/buying-all-themes.png)

### 7.7 AURI - 012 (Sky Blue)

AURI - 012 is a light theme with a sky blue header, a pale sky sidebar and deeper blue buttons and links.

![Sky Blue library](screenshots/sky-blue/01-library.png)

![Sky Blue Purchase Order form](screenshots/sky-blue/02-purchase-order-form.png)

![Sky Blue Purchase Order list](screenshots/sky-blue/03-purchase-order-list.png)

![Sky Blue Buying module](screenshots/sky-blue/04-buying.png)

## Limits

- A theme applies to the desk. It does not change the website, the login page or print formats.
- Hiding the sidebar can leave an empty area on some pages.
- The preview does not show component styles or custom fonts.

## What Theme Manager does not change

- The website, the login page and print formats.
- Frappe or ERPNext files. The app adds its own CSS after the standard CSS. Clear **Enable Theme Manager** to remove it.
- Emoji and images.

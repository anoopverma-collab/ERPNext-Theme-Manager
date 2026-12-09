# Decisions

Choices made where the specification was silent, unclear or not possible as written.

## Standard Frappe is not changed

1. **The app adds CSS and does not override files.** `theme_loader.js` adds one `<style>` tag last in `<head>`. It sets Frappe CSS variables and a small set of rules. Clear **Enable Theme Manager** to remove it. The app has no override hooks and edits no Frappe or ERPNext file.
2. **Frappe 16 uses espresso tokens and `es-button`.** Buttons are `.es-button[data-variant="solid"]`, not only `.btn.btn-primary`. The app sets `--bt-solid-*` tokens and keeps the older `.btn` selectors for compatibility.
3. **Frappe 16 or later.** The installer stops on an older version.

## Themes

4. **ERPNext Classic overrides nothing.** It is the standard look. A blank or zero field in any theme also keeps the standard value.
5. **Names.** ERPNext Classic keeps its name. The other pre-built themes are Auriga IT 001 to 011. The description is one plain line about the colors, with no style name. The style names are in the User Guide.
6. **ERPNext Classic is first in the library.** The library sorts by name, then moves Classic to the front. The Theme list view in the desk sorts by creation date, oldest first. Classic was created first, so it leads. A theme you make goes to the end.
7. **Pre-built themes are locked** with `is_system`. Users copy them with **Save as New**. Only trusted patches change them with `frappe.db.set_value`.
8. **Page-color themes 012 to 015 were removed.** They were Periwinkle, Dusty Violet, Steel Blue and Deep Teal. The patch `remove_colour_themes` moves their users to the closest theme, so nobody is left with a missing theme. The animation styles they used stay available.
9. **High Contrast removed.** A patch deletes it only when nobody uses it.
10. **Enterprise themes use no brand assets.** They are original palettes in a similar style.

## Which theme a user sees

11. **Order:** personal choice, user assignment, company assignment, organization default, standard. Only Active themes count.
12. **Settings gates.** Each switch in Theme Manager Settings turns one feature off for everyone. `get_single_value` returns 0 for a field that was never stored, so a patch sets a default only when no row exists.

## CSS safety

13. **The server builds and validates the CSS.** Colors, fonts and numbers pass a strict check. Custom CSS is off unless **Allow Custom CSS** is set. The app rejects `@import`, `javascript:`, `expression(`, `<` and `>`.
14. **Custom fonts** must be public, 2 MB or smaller, of four allowed types, and have a safe file name.
15. **Selector lists use one helper.** `f"{A}:hover"` on a list adds `:hover` to the last selector only. The `on()` helper adds the suffix to each selector. A test fails on the old form.

## Readability

16. **Text color is picked for contrast.** The header, the sidebar and buttons get white or dark text by luminance.
17. **Muted text must reach AA (4.5 to 1).** The header and sidebar fade their text to 72%. The preset test checks the faded color.
18. **Icon colors need 3 to 1.** The check runs per zone (header, sidebar, page). A color that fails in one zone is skipped there only.
19. **Selected sidebar row.** On a dark sidebar with light cards the standard row is white on white. The builder adds a tint of the sidebar text color.
20. **Form Background has no contrast check.** The theme author chooses a color that works with the Text Colour.

## Motion

21. **All motion sits inside `prefers-reduced-motion: no-preference`.** A test checks every rule that animates.
22. **Effects stay off forms, lists and reports.** Those screens must stay calm.
23. **Slide Reveal uses no `forwards` fill.** A kept transform would break sticky and fixed children.
24. **Effects use the theme accent only.** No hard-coded brand colors. A white glass highlight is allowed.

## Fields and DocTypes

25. **One place to make a theme.** Theme link fields use `only_select`, so they cannot create a theme. User Theme Preference has `in_create`, so it has no New button.
26. **Property Setters over Custom Fields.** To fix a broken `depends_on` on a standard field, use a Property Setter. It overrides the property without changing the Custom Field.

## Permissions

29. **No role names in the code.** Access follows the DocType permissions. Reading a theme is enough to apply it to yourself. Creating a theme is enough to apply one to everyone. Users who can write all themes also see other people's drafts in the library. Change who may do what in the Role Permission Manager.
30. **A new theme starts Active.** Draft and Inactive stay as choices, and nobody can apply them.

## Live updates

32. **Open tabs listen for a realtime event.** `drop_boot_cache` also sends `theme_manager_changed`, after the commit. The tab fetches `get_active_theme` again with GET, because the endpoint allows GET only. Saving a theme refreshes its own tab directly, so it works without a realtime connection.

33. **Desk files are Frappe bundles.** `hooks.py` includes `theme_manager.bundle.js` and `theme_manager.bundle.css`. Frappe puts a content hash in the file name, so no browser keeps a stale copy. The CSS bundle holds its styles directly, because an `@import` fails when Frappe builds from a temporary copy.

## Status colors

31. **Dark themes brighten the status dot and the progress track.** Frappe dark mode used the dark tint for the dot and a fixed gray for the track. Both fell below 1.4 to 1 against the row. Light themes get darker text on four pill colors that were below AA. Classic stays as Frappe ships it.

## Testing

27. **Integration tests roll back.** `tearDown` rolls back and clears caches. They never change a real user preference.
28. **A headless browser checks the real desk CSS.** It loads the built `desk.bundle` CSS and checks 23 contrast pairs for each theme.

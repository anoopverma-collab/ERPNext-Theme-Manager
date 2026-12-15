# Theme Manager: functional test cases

**Auto** cases run with `bench --site <site> run-tests --app theme_manager`. The run has 80 unit tests and 80 integration tests. **Manual** cases need a browser.

Unit tests need no site. Run them from the app root with the bench Python.
Test modules: `test_css.py` (CSS), `test_effects.py` (EFF), `test_icons.py` (ICN), `test_components.py` (CMP), `test_assets.py` (AST), `test_assignment.py` (ASG), `test_permissions.py` (PRM), `test_patches.py` (PAT), `test_functional_round.py` (FNC), `test_doctype_entries.py` (DTE).

## 1. Library and apply

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| LIB-01 | Library opens | Open `/desk/theme-manager` | Cards show | Manual |
| LIB-02 | ERPNext Classic is first | Open the library | The first card is ERPNext Classic. The rest follow in name order. | Auto: PRM `test_library_lists_erpnext_classic_first` |
| LIB-03 | Drafts of others stay hidden | Open the library as a plain user | Another user's Draft theme is not listed | Auto: PRM `test_library_hides_other_peoples_drafts` |
| LIB-04 | Preview is safe | Select a card | The preview changes. The live desk does not. | Manual |
| LIB-05 | Apply to Me | Select **Apply to Me** | The desk changes without a reload | Auto: FNC apply and reset tests |
| LIB-06 | Reset | Apply Classic | The standard look returns | Auto: FNC apply and reset tests |
| LIB-07 | Only Active themes apply | Apply an Inactive theme | Refused | Auto: PRM `test_only_active_themes_can_be_applied` |
| LIB-09 | Open tab updates live | Keep one tab open. Change the theme in a second session. | The first tab restyles without a reload. Also for an edit of the applied theme. | Auto: PRM `TestLiveUpdate`, DTE `test_open_tabs_listen_for_theme_changes`. Browser check done once with two sessions. |
| LIB-08 | Apply to Everyone | As a manager, select **Apply to Everyone** | Users without a choice see the theme | Auto: PRM `test_theme_administrator_can_set_the_organization_theme` |

## 2. Which theme wins

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| RES-01 | Order of rules | Set a personal choice, a user assignment, a company assignment and an organization default | Personal wins, then user, company, organization | Auto: ASG tests |
| RES-02 | No rule | Clear all four | Standard ERPNext | Auto: ASG tests |
| RES-03 | Disabled manager | Clear **Enable Theme Manager** | Standard ERPNext for everyone | Auto: PRM `test_disabled_manager_restores_standard_look` |
| RES-04 | Customization off | Clear **Allow User Customization** | A personal choice is ignored | Auto: PRM tests |

## 3. CSS builder

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| CSS-01 | Classic adds nothing | Build the CSS for Classic | Empty output | Auto: CSS `test_classic_theme_overrides_nothing` |
| CSS-02 | Colors map to variables | Set a primary color | `--primary` has the color | Auto: CSS `test_colours_map_to_frappe_variables` |
| CSS-03 | Bad values are dropped | Give a bad color or font | The value is dropped | Auto: CSS `test_invalid_colour_is_dropped`, `test_unknown_font_is_dropped` |
| CSS-04 | Zero means standard | Set numbers to 0 | No override | Auto: CSS `test_zero_number_means_keep_standard` |
| CSS-05 | Hidden sidebar | Clear **Sidebar Visibility** | A hide rule exists | Auto: CSS `test_hidden_sidebar_adds_rule` |
| CSS-06 | Custom CSS gate | Add Custom CSS with the gate off, then on | Used only when on | Auto: CSS `test_custom_css_needs_permission_flag` |
| CSS-07 | Blocked tokens | Add `@import` or `<script>` | Refused | Auto: CSS `test_blocked_css_tokens` |
| CSS-08 | Form background | Set a Form Background | Only the form body changes | Auto: CSS `test_form_background_only_touches_the_form` |
| CSS-09 | Workspace page color | Build a themed page | Workspace body shows the page color | Auto: CSS `test_workspace_body_shows_the_page_colour` |
| CSS-10 | Dark scheme | Build each theme | Scheme is dark for the dark themes only | Auto: CSS `test_scheme_follows_the_palette` |
| CSS-11 | Create button follows color | Set a Button Colour | `--bt-solid-*` tokens use it. Delete buttons are left alone. | Auto: CSS `TestSolidButton` |
| CSS-12 | Selected sidebar row | Dark sidebar with light cards | A tint rule exists. Light sidebars and dark themes have none. | Auto: CSS `TestMutedInkAndActiveRow` |

## 4. Readability

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| RDY-01 | Text reaches AA | Check every pre-built theme | 4.5 to 1 or more on each surface | Auto: CSS `test_presets_are_readable` |
| RDY-02 | Faded text reaches AA | Check muted header and sidebar text | 4.5 to 1 or more | Auto: CSS `test_muted_ink_in_header_and_sidebar_stays_readable` |
| RDY-03 | Button text in all states | Check rest, hover and active | 4.5 to 1 or more | Auto: CSS `test_text_stays_readable_in_every_state` |
| RDY-04 | Distinct surfaces | Check page, content and sidebar colors | Three different colors | Auto: CSS `test_presets_have_distinct_surfaces` |
| RDY-06 | Status colors on dark themes | Check the status dot and the empty progress bar against the row | Dot is 3 to 1 or more. Track is 1.5 to 1 or more. | Auto: CSS `TestDarkStatusColours`. Browser check done once. |
| RDY-07 | Status labels on light themes | Check blue, cyan, light-blue and amber pill text | 4.5 to 1 or more | Auto: CSS `TestLightPillText`. Browser check done once. |
| RDY-05 | Contrast in a real browser | Load the real desk CSS in headless Chromium | 23 pairs pass for each theme | Done once, when the app had 16 themes: 368 checks pass |

## 5. Animation

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| EFF-01 | Every style builds | Build each of the 12 styles | Balanced CSS | Auto: EFF `test_every_style_produces_balanced_css` |
| EFF-02 | Unknown style | Give a bad style name | No CSS | Auto: EFF `test_blank_or_unknown_style_gives_nothing` |
| EFF-03 | Reduced motion | Check each moving rule | It sits in `prefers-reduced-motion: no-preference` | Auto: EFF `test_motion_only_runs_when_the_user_allows_it` |
| EFF-04 | Calm screens | Check each style | No rule touches lists, grids or form fields | Auto: EFF `test_effects_stay_off_forms_and_lists` |
| EFF-05 | Hover only on hover | Check every hover rule | `:hover` is on each selector | Auto: EFF `TestHoverSelectors` |
| EFF-06 | Animations gate | Clear **Allow Animations** | No effect CSS | Auto: EFF `test_theme_needs_animations_switched_on` |
| EFF-07 | Style names match | Compare code and DocType options | Same 12 names in the same order | Auto: EFF `test_style_names_match_the_doctype_options` |
| EFF-08 | All style and theme pairs | Load every theme with every style in a browser | No dropped CSS rule | Done once, when the app had 16 themes: 208 pairs pass |

## 6. Icons

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| ICN-01 | Icon fields | Set colors, size and weight | Variables and rules appear | Auto: ICN tests |
| ICN-02 | Contrast guard | Set a color that fails on one zone | Skipped in that zone only | Auto: ICN tests |
| ICN-03 | Buttons keep their ink | Check `.btn` and `.es-button` | Icons use `currentColor` | Auto: ICN tests |
| ICN-04 | Create button icons | Open a list view | The plus sign and arrow are visible | Done once in headless Chromium |

## 7. Upgrade and patches

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| PAT-01 | Animations default | Run the patch on a site that never stored the field | The field is 1 | Auto: PAT `test_sets_the_default_when_nothing_was_ever_stored` |
| PAT-02 | A choice to turn it off stays | Store 0, run the patch | Stays 0 | Auto: PAT `test_never_overwrites_a_choice_to_turn_it_off` |
| PAT-03 | Patch is repeatable | Run twice | Same result | Auto: PAT `test_running_twice_changes_nothing` |
| PAT-04 | New themes added, High Contrast removed | Run the patch | New themes exist. Unused High Contrast is gone. | Auto: PAT `TestAddEnterpriseThemes` |
| PAT-05 | Used High Contrast stays | Use it as the default, run the patch | The theme stays | Auto: PAT `test_keeps_high_contrast_while_someone_uses_it` |
| PAT-06 | Names | Run the rename patch | Names are AURI - 001 to 017. Codes stay. | Auto: PAT `TestPrefixPrebuiltThemeNames` |
| PAT-08 | Retire the page-color themes | Run `remove_colour_themes` with users on them | The four themes are gone. Users move to Modern Light or Modern Dark. | Auto: PAT `TestRemoveColourThemes` |
| PAT-09 | Plain descriptions | Run `rewrite_theme_descriptions` | Pre-built themes get the short text. Own themes are unchanged. | Auto: PAT `TestRewriteThemeDescriptions`, EFF `TestDescriptions` |
| PAT-10 | Add Sky Blue | Run `add_sky_blue_theme` twice | AURI - 012 exists once. No other theme changes. | Auto: PAT `TestAddSkyBlueTheme` |
| PAT-07 | Theme count | Count themes | 13 | Auto: `test_theme.py` |

## 8. Permissions and forms

| ID | Case | Steps | Expected | Type / test |
|---|---|---|---|---|
| PRM-01 | A new theme starts Active | As a Theme Designer, create a theme | Saved as Active | Auto: PRM `test_a_new_theme_starts_active_for_whoever_may_create_it` |
| PRM-02 | Whoever may create can apply for everyone | As a Theme Designer, apply own theme to Me and to Everyone | Both work | Auto: PRM `test_whoever_may_edit_themes_can_apply_for_me_or_for_everyone` |
| PRM-03 | Administrator cannot delete | Delete a theme | Refused by default | Auto: PRM `test_theme_administrator_can_create_but_not_delete` |
| PRM-04 | Locked themes | Edit or delete a pre-built theme | Refused | Auto: FNC tests |
| PRM-05 | Duplicate | Select **Save as New** | A copy exists. The source is unchanged. | Auto: PRM `test_duplicate_leaves_source_unchanged` |
| DTE-01 | Link fields only pick | Open a theme link field | No "Create a new Theme" | Auto: DTE tests |
| DTE-02 | Preference has no New button | Open the User Theme Preference list | No New button | Auto: DTE tests |
| FNT-01 | Fonts | Use a custom font | Needs both Allow Upload and Allow Custom Fonts | Auto: AST `test_font_is_ignored_unless_allowed` |

## 9. Not tested by script

- The look of each theme on every desk page. Screenshots in `docs/screenshots/` show the library page for each theme.
- A real user session on a production site.
- The login page, the website and print formats. They are not themed.

## Browser test as an end user (15 December 2026)

A real Chromium browser, two throwaway users (a plain user and a Theme Designer) on `standard-v16.local`. 21 of 22 checks passed. The full report with screenshots is `Theme_Manager_End_User_Test_Report.md`.

| ID | Area | Check | Expected | Result |
| --- | --- | --- | --- | --- |
| E-01 | Library | Open Theme Manager | 18 cards: ERPNext Classic and AURI - 001 to 017. No "Auriga IT". | Pass |
| E-02 | Library | Select a card as a plain user | **Apply to Me** and **Open** show. **Apply to Everyone** does not. | Pass |
| E-03 | Apply | Apply each of the 17 AURI themes | The colour variable matches the preset. The card shows **Applied**. | Pass |
| E-04 | Apply | Reload the page | The theme stays | Pass |
| E-05 | Loader | Show **Please wait** on Ring, Orbit, Dots, Bars and Pulse themes | The spinner and the overlay use the theme loader | Pass |
| E-06 | Loader | Turn on browser reduce-motion | The loader keeps its shape and holds still | Pass |
| E-07 | Permissions | A plain user calls apply to everyone, edits a theme, creates a theme | The server answers 403 each time | Pass |
| E-08 | Reset | **Reset My Theme** | A confirmation shows. The user returns to the organization theme. | Pass |
| E-09 | Designer | Open a new Theme | **Loader Style** shows five styles | Pass |
| E-10 | Designer | Save a theme with Loader Style Orbit, then apply it | The theme accent and the Orbit loader show | Pass |
| E-11 | Designer | Edit a pre-built theme | The server answers 403 | Pass |
| E-12 | Forms | Open a new Stock Entry | No `depends_on` error | Pass |
| E-13 | Forms | Open a new Subcontracting Receipt | No `depends_on` error | **Fail.** Caused by the missing `india_compliance` app, not by Theme Manager. |

# UAT checklist

User acceptance checks for Theme Manager. Back to the [README](../README.md).

Use a light theme and a dark theme. Run each check with the desk in Light mode and in Dark mode.

| ID | Check | Expected result | Automated test |
| --- | --- | --- | --- |
| AT-001 | Open `/desk/theme-manager` | Available themes show | Manual |
| AT-002 | Select a pre-built theme | A preview shows | Manual |
| AT-003 | Select Apply to Me | The desk changes without a reload | `test_apply_and_reset_user_theme` |
| AT-004 | Create a new theme | The theme saves | `test_a_new_theme_starts_active_for_whoever_may_create_it` |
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
| AT-013 | Choose a loader style on a theme | The spinner and the Please wait screen change shape | Manual and browser test E-05 |
| AT-014 | Apply one of AURI - 013 to 017 | The desk takes the theme colors | Browser test E-03 |

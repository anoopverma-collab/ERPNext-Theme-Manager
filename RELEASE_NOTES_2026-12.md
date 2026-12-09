# Theme Manager release notes, December 2026

Version 0.0.1. Tested with Frappe 16.60 and ERPNext 16.

## What is new

- **12 themes.** ERPNext Classic and Auriga IT 001 to 011. ERPNext Classic is always first.
- **12 animation styles.** Six are new in this release: Aurora, Shimmer, Ripple, Slide Reveal, Soft Pulse and Glide.
- **Icon styling.** Set the color, active color, size and weight of icons.
- **Themed Create button.** It follows the Button Colour of the theme.
- **Documentation.** A User Guide with screenshots, test cases and design decisions.

## What was fixed

- Cards no longer move when the pointer is away.
- The plus sign and arrow on the Create button are visible.
- The selected sidebar row is visible on dark sidebars.
- Muted header and sidebar text reaches the AA contrast level.

## What was removed

- The High Contrast theme.
- Auriga IT 012 to 015 (Periwinkle, Dusty Violet, Steel Blue and Deep Teal). Anyone who used one moves to Modern Light or Modern Dark when you run migrate.

## Upgrade

1. Pull the app.
2. Run `bench --site <site> migrate`.
3. Hard-refresh the browser with Ctrl+Shift+R.

Migrate adds the new themes and refreshes the pre-built ones. Your own themes, assignments and personal choices stay unchanged.

## Known limits

- A theme applies to the desk only. It does not change the website, the login page or print formats.
- The preview does not show component styles or custom fonts.
- Hiding the sidebar can leave an empty area on some pages.
- The Soft Pulse unread-badge target is not confirmed on every desk page.

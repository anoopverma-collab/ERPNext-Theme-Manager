# Theme Manager

Choose, design and apply ERPNext themes without code. Theme Manager is an independent Frappe app. It adds CSS after the standard styles and changes no Frappe or ERPNext file.

## Features

- 13 pre-built themes: ERPNext Classic and Auriga IT 001 to 012, in light and dark designs.
- A theme form with a live preview. Make your own theme, or copy one with **Save as New**.
- 12 animation styles and icon styling.
- Apply a theme to yourself, to a user, to a company or to everyone.
- Open tabs update live, with no reload.
- Readable by design: the app picks readable text and checks icon contrast.
- Standard Frappe permissions, with no role names in the code.

## Screenshots

![Theme library](docs/screenshots/pages/01-library.png)

![Purchase Order form on three themes](docs/screenshots/all-themes/purchase-order-form-all-themes.png)

More images are listed in the [screenshot index](docs/screenshots/README.md).

## Requirements

- Frappe 16 or later
- ERPNext

## Install

1. Run `bench get-app` or place the app in `apps/`.
2. Run `bench --site <site> install-app theme_manager`.
3. Run `bench --site <site> migrate`.

The installer creates the roles Theme Administrator and Theme Designer, and the pre-built themes.

## Quick start

1. Open `/desk/theme-manager`.
2. Select a theme card to see a preview.
3. Select **Apply to Me**. Select **New Theme** to make your own.

## Documentation

| Document | Content |
| --- | --- |
| [User Guide](docs/USER_GUIDE.md) ([PDF](docs/Theme_Manager_User_Guide.pdf)) | All steps and settings |
| [Choose a theme](docs/USER_GUIDE.md#part-1-choose-a-theme) | Preview, apply and the pre-built themes |
| [Make your own theme](docs/USER_GUIDE.md#part-3-make-your-own-theme) | Every tab of the theme form |
| [Animation styles](docs/USER_GUIDE.md#part-4-animation-styles) | The 12 styles |
| [Administer](docs/USER_GUIDE.md#part-5-administer-theme-manager) | Settings, assignments, roles and DocTypes |
| [Problems and answers](docs/USER_GUIDE.md#part-6-problems-and-answers) | Common questions |
| [UAT checklist](docs/UAT_CHECKLIST.md) | Acceptance checks |
| [Test cases](docs/TEST_CASES.md) | Functional test cases and the tests that cover them |
| [Decisions](DECISIONS.md) | Why the app works as it does |

## Tests

Run `bench --site <site> run-tests --app theme_manager`.

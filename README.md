<h1 align="center">Theme Manager</h1>

<p align="center">Choose, design and apply ERPNext themes without code.</p>

<p align="center">
  <a href="https://github.com/anoopverma-collab/ERPNext-Theme-Manager/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/anoopverma-collab/ERPNext-Theme-Manager/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Frappe 16" src="https://img.shields.io/badge/Frappe-16-0369A1">
  <img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB">
  <img alt="License MIT" src="https://img.shields.io/badge/License-MIT-green">
</p>

<p align="center">
  <a href="https://github.com/anoopverma-collab/ERPNext-Theme-Manager/raw/main/docs/Theme_Manager_User_Guide.pdf"><img alt="Download the User Guide (PDF)" src="https://img.shields.io/badge/Download-User%20Guide%20(PDF)-0369A1?style=for-the-badge"></a>
  <a href="https://github.com/anoopverma-collab/ERPNext-Theme-Manager/archive/refs/heads/main.zip"><img alt="Download the app (ZIP)" src="https://img.shields.io/badge/Download-App%20(ZIP)-2563EB?style=for-the-badge"></a>
  <a href="docs/USER_GUIDE.md"><img alt="Read the User Guide" src="https://img.shields.io/badge/Read-User%20Guide-475569?style=for-the-badge"></a>
</p>

<p align="center">
  <img alt="Theme library" src="docs/screenshots/pages/01-library.png" width="860">
</p>

Theme Manager is an independent Frappe app. It adds CSS after the standard styles and changes no Frappe or ERPNext file.

## Features

- **18 pre-built themes:** ERPNext Classic and AURI - 001 to 017, in light and dark designs.
- **Loader styles:** each theme draws the loading sign in its own shape: Ring, Dots, Pulse, Bars or Orbit.
- **Your own themes:** a theme form with a live preview. Copy any theme with **Save as New**.
- **12 animation styles** and icon styling.
- **Flexible scope:** apply a theme to yourself, to a user, to a company or to everyone.
- **Live updates:** open tabs change theme with no reload.
- **Readable by design:** the app picks readable text and checks icon contrast.
- **Standard permissions:** Frappe DocType permissions, with no role names in the code.

## Screenshots

<p align="center">
  <img alt="Purchase Order form on three themes" src="docs/screenshots/all-themes/purchase-order-form-all-themes.png" width="860">
</p>

The General Ledger, a large report, on two themes. Theme 1 is AURI - 001 (Modern Light). Theme 2 is AURI - 002 (Modern Dark).

| Theme 1: AURI - 001 | Theme 2: AURI - 002 |
| --- | --- |
| ![General Ledger on Theme 1](docs/screenshots/real/report-theme-1.png) | ![General Ledger on Theme 2](docs/screenshots/real/report-theme-2.png) |

**AURI - 012 (Sky Blue).** A light theme with a sky blue header and deeper blue buttons.

| Library | Purchase Order form |
| --- | --- |
| ![Sky Blue library](docs/screenshots/sky-blue/01-library.png) | ![Sky Blue Purchase Order form](docs/screenshots/sky-blue/02-purchase-order-form.png) |
| **Purchase Order list** | **Buying module** |
| ![Sky Blue Purchase Order list](docs/screenshots/sky-blue/03-purchase-order-list.png) | ![Sky Blue Buying module](docs/screenshots/sky-blue/04-buying.png) |

More images are listed in the [screenshot index](docs/screenshots/README.md).

## Requirements

- Frappe 16 or later
- ERPNext

## Install

1. Run `bench get-app https://github.com/anoopverma-collab/ERPNext-Theme-Manager`. You need access to the repository. You can also place the app in `apps/`.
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

A [GitHub Actions workflow](.github/workflows/ci.yml) runs the checks and the full test suite on every push and pull request. It builds Frappe 16 and ERPNext, installs the app and runs all its tests.

## License

MIT. See [license.txt](license.txt).

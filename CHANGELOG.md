# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/). A change that asks a plugin to change its HTML raises the first number, or the middle one while it is 0.

## [0.3.0] - 2026-12-30

The first public version. The rules are in `DESIGN.md`.

### Added
- `kit/kit.css`: page head with state and tabs, what needs a person (`ak-need`), a strip of figures (`ak-now`), two weeks as a calendar (`ak-days`), rows that open, tables that become blocks on a phone, the parts of a settings form at the side (`ak-form`), switches, choice cards, pills, network logos and a Save bar.
- `kit/kit.js`: tabs, parts of a form, views and rows. Each screen on its own, with any names.
- `tools/vendor_into.py`: copies a tagged kit into a plugin, with a lock and a test that fails when the copy was edited in place.

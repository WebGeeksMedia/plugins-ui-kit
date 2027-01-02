# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/). A change that asks a plugin to change its HTML raises the first number, or the middle one while it is 0.

## [0.6.0] - 2027-01-02

A plugin that has 0.5 needs no other HTML. In a left-to-right admin only the ring around a tick box changes its color.

### Added
- Right-to-left languages get the same screen mirrored. Code stays left to right.
- Windows contrast themes: switches, the arrow of a row, icons, logos, bars, the open tab and the chosen part or card can be seen.
- `data-ak-stays` for a form that is answered with a file, so it can be sent more than once.
- The event `ak:saved` for a plugin that saves without a new page. What the form holds then is the new start for "not saved".
- `data-ak-version` on `<html>` says which copy of the script runs. The browser's console says so when a newer copy could not run because an older one was first.
- The title of a row may be an `h3` too, which fits below the `h2` of its card. The demo page has it, and `role="status"` on `ak-found`.

### Fixed
- The ring of a tick box, a radio button and a switch is darker: 3.66:1 or more against the page and the card, where it was 2.68:1.
- A form that a script keeps on the page is not locked any more, whatever place the script listens in. Before, its button could turn for good.
- A link or an address that names a row in another tab, or in a closed part of a form, opens that too.
- Fields that open give the keyboard to the first field a person can use, not to a hidden or disabled one.

## [0.5.0] - 2027-01-01

A plugin that has 0.4 needs no other HTML: the question before leaving works with the Save bar it has.

### Added
- The browser asks before the page goes while a form with a Save bar has something that is not saved.
- `data-ak-copy` in an `ak-copy`: a button that copies an address or code and says so beside it, also for a screen reader and on a site without https.
- `ak-code`: code to read and to copy.
- Help texts (`description`) in a settings table are read out with their control by a screen reader. What a plugin has tied itself stays.

### Changed
- The Save bar says "not saved" only while a value is another one than at the start. Before, a change that was taken back still counted.

## [0.4.3] - 2026-12-31

### Fixed
- The ring of a white button, a field or a choice lies on its border, so one line shows where two stood side by side. A blue button keeps the gap, or its ring could not be seen. Tick boxes, radio buttons and switches have a soft ring that touches them, and only with the keyboard.

## [0.4.2] - 2026-12-31

### Fixed
- The parts of a settings form (`ak-sections`) wrap when they stand in a row, so all of them show on a phone. Before, the row scrolled sideways without a sign, and the open part could be out of sight.
- A blue button that opened a question turns white while the question is open, so one blue button is left: the answer.
- The words beside a tick box, a radio button or a switch in a settings table are 36 px high with a mouse and 44 px on a phone, as the rules ask. Before, 35 and 37 px.

## [0.4.1] - 2026-12-31

### Fixed
- A notice that another plugin draws itself (`notice` with a class of its own, no `notice-success` and the like) keeps its own border, space and parts. Before, a colored edge could stand outside the card and the button that closes it could stick out on the right.

## [0.4.0] - 2026-12-30

More parts for screens with long settings and lists. The look is the one of 0.3.0, and a plugin that has it needs no other HTML.

### Added
- `ak-ask` with `data-ak-open` and `data-ak-close`: a question in the page, in place of the browser's own dialog. `ak-extra` with the same attributes for fields that open, also when the browser refuses a value in them.
- `data-ak-list` with `data-ak-only` and `data-ak-is`: a filter for rows that are on the page already, and `ak-found` for when none is left. A row that the filter hides loses its tick.
- `ak-tick`, `ak-all` and `ak-chosen`: many rows at once.
- `ak-line`, `ak-unit`, `ak-short`, `ak-wide`: a saved key beside its test, a number beside its unit.
- `ak-fold` and `ak-help` for help text, `ak-sub` for a second line in a cell, `ak-back` for the way back to a list.
- `button is-danger` for what cannot be undone, `ak-choices is-many` for three or more cards.
- `wrap ak is-part` for a few parts inside another screen, such as a box in the editor or a popup.

### Fixed
- An address that names a row (`#row-id`) opens that row when the page loads, so a link still works when a filter needs a new page.
- `ak-seg-item` is 36 px high with a mouse, as the rules ask. In a stacked table a cell without `data-label` has the full width.
- A label in `ak-kv` does not break inside a word, and the Save bar does not cover the field that gets the keyboard.
- The button that closes a notice is 36 px, and 44 px on a phone.
- Two cards side by side (`ak-cols`) have the usual space between them when they stack on a phone, not twice as much.
- Help text (`p.description`) below a control has 10 px of space, also outside a settings table.
- `ak-seg is-filter` shows all its choices on a phone. The arrow of a row is 36 px wide, as the rules ask. A pill in a stacked table keeps its own width. In the strip a text without a picture starts below its label.

## [0.3.0] - 2026-12-30

The first public version. The rules are in `DESIGN.md`.

### Added
- `kit/kit.css`: page head with state and tabs, what needs a person (`ak-need`), a strip of figures (`ak-now`), two weeks as a calendar (`ak-days`), rows that open, tables that become blocks on a phone, the parts of a settings form at the side (`ak-form`), switches, choice cards, pills, network logos and a Save bar.
- `kit/kit.js`: tabs, parts of a form, views and rows. Each screen on its own, with any names.
- `tools/vendor_into.py`: copies a tagged kit into a plugin, with a lock and a test that fails when the copy was edited in place.

# Plugins UI Kit

![WordPress](https://img.shields.io/badge/WordPress-wp--admin-21759B?logo=wordpress&logoColor=white)
![CSS and JS](https://img.shields.io/badge/CSS%20%2B%20JS-no%20build%20step-1572B6)
![Python](https://img.shields.io/badge/copy%20tool-Python%203-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/badge/license-GPL--2.0--or--later-blue)](LICENSE)

One look for the wp-admin screens of WordPress plugins: tabs, settings in parts, tables that stack on a phone, rows that open, and a list of what needs a person first. Plain CSS and a small script, with no build step and nothing to install.

![The demo page: what needs a person, a strip of figures and rows that open](docs/demo.png)

We made it for our own plugins. You are welcome to use it in yours, free or paid, under the GPL.

## Use it in your plugin

1. Clone this repo and check out a version: `git checkout v0.6.0`.
2. Copy `kit/kit.css` and `kit/kit.js` into your plugin, for example into `assets/kit/`. Or let the tool do it, which also adds a small test that notices when the copy was edited:

   ```
   python3 tools/vendor_into.py "<your repo>" <plugin folder> --no-name-check
   ```

3. Follow "Put it into a plugin" below, and take the HTML of each part from `demo/index.html`.

The kit comes as it is, with no support promised. Bug reports and small fixes are welcome.

## Who uses it

[AI Semantic Internal Links](https://github.com/WebGeeksMedia/ai-semantic-internal-links), from the release after 1.2.1.

## How it works

- `kit/kit.css` and `kit/kit.js` are the design. `demo/index.html` shows every part with its HTML; open it through a local web server.
- A plugin carries a **copy** in `<plugin>/assets/kit/`. Nothing has to be installed on a site first, and an update of one plugin never changes the screens of another.
- Where two plugins meet on one screen, such as boxes in the editor (`is-part`), the page has two copies: the script that loads first runs for both, and of two equal rules in the styles the last one wins. So a box there should also work with an older kit. `data-ak-version` on `<html>` says which script runs, and the browser's console says so when a newer one could not.
- Beside the copy a plugin keeps its own small CSS and script for what only it has.

## Change the design

`DESIGN.md` has the rules: what comes first on a screen, sizes, colors, spaces. Read it before you change `kit/`.

1. Edit `kit/`, run the tests, raise the version in both files and in `CHANGELOG.md`, commit, `git tag v<version>`.
2. For each plugin: `python3 tools/vendor_into.py "<repo>" <plugin folder>`, look at its screen, commit there, release when that plugin is ready.
3. `python3 tools/vendor_into.py "<repo>" --status` says whether a plugin is behind or its copy was edited.

A plugin may stay on an older version as long as it likes. Its own test (`php tests/plugins-ui-kit.php`) only fails when the copy was edited in place.

## Put it into a plugin

1. Copy it in (step 2 above).
2. On the plugin's own screens only, load it under the plugin's own names, so two plugins never share one:

   ```php
   wp_enqueue_style( 'my-plugin-kit', $url . 'kit/kit.css', array(), MY_PLUGIN_VERSION );
   wp_enqueue_style( 'my-plugin-admin', $url . 'admin.css', array( 'my-plugin-kit' ), MY_PLUGIN_VERSION );
   wp_enqueue_script( 'my-plugin-kit', $url . 'kit/kit.js', array(), MY_PLUGIN_VERSION, false );
   ```

3. Give the screen `class="wrap my-plugin ak"` and `data-ak-name="my-plugin"`, and take the HTML of each part from the demo page. It can be done part by part: what has no `ak-` class keeps its old look, apart from WordPress's own buttons, fields and tables, which change at once.
4. Keep the plugin's own script. The kit does what the table below says, and nothing else.

| Attribute | What it does |
|---|---|
| `data-ak-panel` with an `id`, and `<a href="#id" data-ak-tab>` | Tabs. The address opens one; without it the first is open |
| `data-ak-part="name"` and `<button data-ak-to-part="name">` | Parts of one form. The open one is remembered |
| `data-ak-view="name"` and `data-ak-to="name"` on a button or link | Views of the same thing, such as a period |
| `ak-row` > `ak-main` with a `button.ak-caret`, then `ak-detail` | A row that opens |
| `<a href="#row-id" data-ak-to-row>` | Opens the row with that `id`, also in another tab, and puts the keyboard there |
| `data-ak-saved` and `data-ak-changed` in an `ak-savebar` | What the bar says before and after something was changed |
| An `ak-savebar` with `data-ak-changed` in a form | The browser also asks before the page goes while something is not saved. A change that is taken back counts as none |
| `data-ak-stays` on a form, or on one of its buttons | For a form that is answered with a file, such as an export. No new page comes, so it can be sent again after 4 seconds |
| The event `ak:saved`, sent to a form by the plugin's script | For a plugin that saves without a new page: `form.dispatchEvent( new CustomEvent( 'ak:saved' ) )` once the answer says it is saved. What the form holds at that moment counts as saved, so nothing should be typed between the save and the answer |
| `<button data-ak-copy="id">` in an `ak-copy`, beside a `role="status"` with `data-ak-copied` and `data-ak-not-copied` | Copies the text or the value of what has that `id` and says so. When the browser refuses, it selects the text |
| `<button data-ak-open="id">` with an `ak-ask` or `ak-extra` of that `id`, and `data-ak-close` inside it | A question in the page, or fields that open. The keyboard goes there and comes back |
| `data-ak-list` around `data-ak-only="word"` buttons and rows with `data-ak-is="word other"` | A filter. The word `all` shows every row |
| `ak-tick` in a row, `ak-all`, and `data-ak-count="%d selected"` in an `ak-chosen` | Many rows at once, inside a `data-ak-list` |
| `is-part` beside `wrap ak` | A few parts inside another screen, without a page of their own |
| `ak-needs-script` | Hidden when there is no JavaScript |
| `ak-stack` on a table, `data-label` on its cells | Blocks in place of columns on a phone |

## Rules

- The shipped files are public on every site that runs the plugin. They should name no person, company or site. The copy tool can check that against your own words: `git config plugins-ui-kit.names <file>`, a YAML file with lists of words. Without a list, copy with `--no-name-check`.
- Text stays at 12 px or more, colors pass WCAG AA, everything works with a keyboard, at 320 px, without JavaScript, right to left and with a Windows contrast theme.
- No PHP in the kit for now: HTML stays in each plugin.

## Tests

```
python3 -m pytest -q tests/test_kit.py
python3 tests/browser.py            # needs Playwright and Chrome
```

The tests that need a list of names are skipped when none is set.

## License

GPL-2.0-or-later, like WordPress. See [`LICENSE`](LICENSE). The network logos are the ones WordPress ships in its Social Icons block; they are trademarks of their owners.

Made by Rajesh Namase at WebGeeksMedia. It started from the look of a plugin by Tushar Thakur.

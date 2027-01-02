# Design of the kit

Surface: **Operate** (a person runs a plugin, a few minutes a day). Familiar patterns and density win over expression. The values live in `kit/kit.css`, at the top of `.wrap.ak`; this file holds the rules.

## Principles

1. **What needs a person over what went well.** The first thing under the tabs is what waits for you, with the button that solves it. A post that went out is one quiet line.
2. **The answer over the word for it.** "Today, 19:00", "enough for 4 days", "$1.84 of $5.00". Never a number the reader has to work out.
3. **Real logos over letters** in every place a network is named.
4. **One copy over a better exception.** A plugin that needs a new part adds it here first.

## System

| Part | Rule |
|---|---|
| Color | Eight cool grays, one blue for what can be pressed or is chosen, and green, amber, red for states only. A state always has an icon or a word too |
| Type | 24 page title, 17 card title, 15 row title, 14 text and controls, 13 meta, 12 the smallest. Figures 24. Weights 400, 500, 600. Numbers in columns are tabular |
| Space | 4, 8, 12, 16, 20, 24, 32. More space around a group than inside it |
| Corners | 16 cards, 12 panels in a card, 10 controls, 8 inside a control and pictures, full for pills. Nothing else |
| Height | Flat page, card, floating (only the Save bar). A card holds panels, never another card |
| Questions | In the page, below the button that asks, with the answer that changes nothing first for the keyboard. Never the browser's own dialog |
| Leaving | The browser asks only while something in a form is not saved. That one question is its own, because a page cannot hold the browser back in another way |
| Help | A text below a control (`description`) is read out with it. In a settings table the script ties the two; elsewhere the HTML needs `aria-describedby` |
| Buttons | One blue button for each task. The rest have a line around them. While a form is sent its button shows that and takes no second press |
| Fields | A line of 3:1 against the card, 16 px letters on a phone |
| Focus | The ring is 3:1 or more against the card and the page |
| Targets | 36 px with a mouse, 44 px on a phone |
| Direction | `start` and `end`, never `left` and `right`, so one file serves both directions. Code runs left to right everywhere |
| Contrast themes | They take backgrounds and shadows away. What shows only by one of these has a rule in the `forced-colors` block |
| Motion | None on load. Color changes take 0.12 s |
| Icons | One set, drawn as masks in the CSS, 2 px round lines. Network logos are the ones WordPress ships in its Social Icons block |
| Words | Sentence case, no full stop on labels and buttons, a button is a verb, dates as "29 Dec" and never as 2026-12-29 |

## Not in it

- Dark mode. wp-admin has none, and a dark panel in a light screen reads as a fault. When WordPress gets one, only the first block of values changes.
- A picture or an animation for its own sake.

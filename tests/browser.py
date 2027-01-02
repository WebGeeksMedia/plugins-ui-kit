"""The script and the look, in Chrome, on the demo page. Usage: python3 tests/browser.py [folder for pictures]"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
bad = 0


def check(name, ok):
    global bad
    print("ok  " if ok else "FAIL", name)
    bad += 0 if ok else 1


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{server.server_port}/demo/index.html"

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    g = b.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    g.on("pageerror", lambda e: errors.append(str(e)))
    seen = lambda s: g.locator(s).is_visible()  # noqa: E731
    g.goto(URL)
    check("the first panel is open, whatever it is called", seen("#overview") and not seen("#results") and not seen("#setup"))
    g.goto(URL + "#setup")
    g.reload()
    check("the address opens a panel", seen("#setup") and not seen("#overview") and g.locator(".ak-tabs [aria-current]").inner_text() == "Settings")
    g.goto(URL + "#nothing")
    g.reload()
    check("an address that names no panel opens the first one", seen("#overview"))
    g.goto(URL + "#row-2")
    g.reload()
    check("an address that names a row opens it, and the keyboard is there", seen("#r2") and g.evaluate("document.activeElement.getAttribute('aria-controls')") == "r2")
    g.goto(URL + "#nothing")
    g.reload()
    c = g.locator("[aria-controls=r1]")
    c.focus()
    g.keyboard.press("Enter")
    check("a row opens with the keyboard", seen("#r1") and c.get_attribute("aria-expanded") == "true")
    g.click(".ak-row h3 >> nth=0")
    check("and closes with a click on it", not seen("#r1") and c.get_attribute("aria-expanded") == "false")
    g.click("text=See what happened")
    check("a link opens the row it names and the keyboard goes there", seen("#r2") and g.evaluate("document.activeElement.getAttribute('aria-controls')") == "r2" and g.locator("#row-2").bounding_box()["y"] < 900)
    g.evaluate("document.querySelector('#row-2').hidden = document.querySelector('#row-2').parentNode.hidden = true")
    g.click("text=See what happened")
    check("a second press leaves it open, and shows it when a filter had hidden it", seen("#r2"))
    g.evaluate("document.querySelector('.notice').insertAdjacentHTML('beforeend', '<button type=button class=notice-dismiss></button>')")
    close = g.locator(".notice-dismiss").bounding_box()
    g.evaluate("document.querySelector('.notice-dismiss').remove()")
    check("the button that closes a notice is big enough", close["width"] >= 36 and close["height"] >= 36)
    g.evaluate("""() => {
        const own = document.createElement('style');
        own.textContent = '.own-notice { position: relative; border: 1px solid #ccc; border-left-width: 4px; padding: 0 } .own-notice::before { content: ""; position: absolute; top: 0; bottom: 0; left: -4px; width: 4px } .own-close { position: absolute; top: 0; right: 1px; width: 20px; height: 20px; padding: 9px }';
        document.head.prepend(own);
        document.querySelector('.notice').insertAdjacentHTML('afterend', '<div class="notice own-notice" id="own"><i class="own-close"></i><p>Theirs.</p></div><div class="notice" id="plain"><p>Plain.</p></div>');
    }""")
    look = g.evaluate("(() => { const s = (i) => getComputedStyle(document.querySelector(i)); return [s('#own').borderLeftWidth, document.querySelector('.own-close').offsetWidth, s('#plain').borderLeftWidth, s('#plain').backgroundColor, s('.notice-success').backgroundColor]; })()")
    g.evaluate("document.querySelectorAll('#own, #plain').forEach((n) => n.remove())")
    check("a notice that another plugin draws keeps its edge and its button", look[:2] == ["4px", 38])
    check("a plain notice is a white card, and a type keeps its color", look[2:] == ["0px", "rgb(255, 255, 255)", "rgb(233, 249, 240)"])
    g.click("[aria-controls=m1]")
    space = g.evaluate("document.querySelector('#m1 .description').getBoundingClientRect().top - document.querySelector('#which').getBoundingClientRect().bottom")
    check("help below a control keeps its distance outside a settings table too", 10 <= space <= 14)
    g.click("[aria-controls=m1]")
    g.locator(".ak-tick").first.click()
    check("a tick shows how many, and what to do with them", g.locator(".ak-chosen b").inner_text() == "1 selected" and not seen("#m1") and g.evaluate("document.querySelector('.ak-all input').indeterminate"))
    g.click(".ak-chosen .button")
    check("the question opens in the page, on the answer that changes nothing", seen("#ask-1") and g.evaluate("document.activeElement.textContent") == "Keep them")
    g.keyboard.press("Enter")
    check("no closes it and the keyboard is back on the button", not seen("#ask-1") and g.evaluate("document.activeElement.dataset.akOpen") == "ask-1")
    g.click("[data-ak-only=bad]")
    check("a filter leaves its rows", seen("#many-1") and not seen("#many-2") and not seen(".ak-found"))

    def state():
        return g.evaluate("[document.querySelector('.ak-all input').checked, document.querySelector('.ak-all input').indeterminate, document.querySelectorAll('.ak-tick input:checked').length]")

    g.locator(".ak-all input").check()
    check("all ticks the rows a filter left, and none it hides", state() == [True, False, 1])
    g.click(".ak-all")
    check("and a second press clears them", state() == [False, False, 0])
    g.click(".ak-all")
    g.click("[data-ak-only=wait]")
    check("and says when none is left", seen(".ak-found") and not seen("#many-1"))
    check("a row that a filter hides is not selected any more", state() == [False, False, 0] and not seen(".ak-chosen"))
    g.click("[data-ak-only=all]")
    g.click(".ak-all")
    check("all ticks all", g.locator(".ak-tick input:checked").count() == 2)
    g.click(".ak-all")
    check("and none hides the bar", not seen(".ak-chosen"))
    g.click("text=Results")
    g.click("[data-ak-view=month] [data-ak-to=year]")
    check("a view opens and the keyboard stays on its button", seen("[data-ak-view=year]") and not seen("[data-ak-view=month]") and g.evaluate("document.activeElement.dataset.akTo") == "year")
    g.click("text=Add it in Settings")
    check("a link opens a panel and a part of it", seen("#n") and not seen("[data-ak-part=general]"))
    g.reload()
    check("the part is remembered", seen("#n"))
    check("nothing is changed yet", seen("[data-ak-saved]") and not seen("[data-ak-changed]"))
    g.click("text=Replace")
    check("fields that open take the keyboard", seen("#k") and g.evaluate("document.activeElement.id") == "k")
    g.set_viewport_size({"width": 1280, "height": 420})
    g.evaluate("window.scrollTo(0, 0)")
    g.focus("#n")
    g.focus("#k")
    check("the Save bar does not cover the field that has the keyboard", g.evaluate("document.querySelector('#k').getBoundingClientRect().bottom <= document.querySelector('.ak-savebar').getBoundingClientRect().top"))
    g.set_viewport_size({"width": 1280, "height": 900})
    g.fill("#n", "50")
    check("the Save bar says that something is", seen("[data-ak-changed]") and not seen("[data-ak-saved]"))
    g.click("[data-ak-to-part=general]")
    g.click("text=Save settings")
    check("a value the browser refuses opens its closed part", seen("#n"))
    g.fill("#n", "5")
    g.evaluate("document.querySelector('#k').value = ''; document.querySelector('#k').required = true")
    if seen("#k"):
        g.click("[data-ak-open=new-key]")
    g.click("text=Save settings")
    check("and closed fields", seen("#k") and g.locator("[data-ak-open=new-key]").get_attribute("aria-expanded") == "true" and g.evaluate("document.activeElement.id") == "k")
    g.evaluate("document.querySelector('#k').required = false")
    g.evaluate("""() => { const f = document.querySelector('form'); window.sent = 0; document.addEventListener('submit', e => { window.sent += e.defaultPrevented ? 0 : 1; }); f.target = 'elsewhere'; }""")
    with g.context.expect_page() as other:
        g.click("text=Save settings")
    g.click("text=Save settings", force=True)
    check("a second press on Save sends nothing", g.evaluate("window.sent") == 1 and g.locator(".ak-savebar .button").get_attribute("aria-busy") == "true")
    other.value.close()
    check("the switch is one only with its class", g.evaluate("[...document.querySelectorAll('input[type=checkbox]')].map(e=>getComputedStyle(e).appearance)") == ["auto", "auto", "auto", "none", "auto"])

    # Leaving, and copying. Chrome asks only after a person did something on the page.
    asked = []
    g.on("dialog", lambda d: (asked.append(d.type), d.dismiss()))
    g.goto(URL + "#setup")
    g.reload()
    g.click("[data-ak-to-part=limits]")
    g.fill("#n", "7")
    check("a change counts", seen("[data-ak-changed]"))
    g.evaluate("location.reload()")
    g.wait_for_timeout(400)
    check("the browser asks before unsaved changes go", asked == ["beforeunload"] and g.locator("#n").input_value() == "7")
    g.fill("#n", "5")
    check("a change that is taken back does not", seen("[data-ak-saved]") and not seen("[data-ak-changed]"))
    g.evaluate("document.querySelector('.ak-section:not(.is-closed)').insertAdjacentHTML('beforeend', '<input type=search id=find><input type=text name=late id=late disabled><button type=button id=elsewhere>x</button>')")
    g.fill("#find", "news")
    g.click("#elsewhere")
    check("a search is no change", seen("[data-ak-saved]"))
    g.evaluate("document.querySelector('#late').disabled = false")
    g.fill("#late", "a")
    check("a field switched on later counts", seen("[data-ak-changed]"))
    g.fill("#late", "")
    check("an empty one does not", seen("[data-ak-saved]"))
    g.reload()
    check("and nothing is asked", asked == ["beforeunload"])
    g.click("[data-ak-to-part=limits]")
    g.fill("#n", "6")
    g.click("text=Save settings")
    g.wait_for_timeout(400)
    check("nothing is asked when it is saved", asked == ["beforeunload"])
    g.goto(URL + "#setup")
    g.reload()
    g.evaluate("document.querySelector('.wrap.ak').insertAdjacentHTML('beforeend', '<form id=other action=#x><button id=go>Go</button></form>')")
    g.click("[data-ak-to-part=limits]")
    g.fill("#n", "8")
    g.evaluate("document.querySelector('#other').action = '/demo/index.html?x'")
    g.click("#go", no_wait_after=True)
    g.wait_for_timeout(4500)
    check("another form asks too, and can be sent again after a no", len(asked) == 2 and not g.locator("#go").get_attribute("aria-busy") and not g.locator("#other").get_attribute("data-ak-sent"))
    g.fill("#n", "5")
    g.goto(URL)
    g.reload()
    g.context.grant_permissions(["clipboard-read", "clipboard-write"])
    g.click("[data-ak-copy=made]")
    g.wait_for_timeout(100)
    says = g.locator("[data-ak-copied]")
    check("a button copies and says so", "An example" in g.evaluate("navigator.clipboard.readText()") and says.inner_text() == "Copied" and g.evaluate("document.activeElement.dataset.akCopy") == "made")
    g.wait_for_timeout(3100)
    check("and is quiet again", says.inner_text() == "")
    g.evaluate("navigator.clipboard.writeText('old')")
    g.evaluate("Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true })")
    g.click("[data-ak-copy=made]")
    g.wait_for_timeout(100)
    check("it copies without https too, and the keyboard stays", says.inner_text().startswith("Copied") and g.evaluate("document.activeElement.dataset.akCopy") == "made")
    g.evaluate("document.execCommand = () => false")
    g.click("[data-ak-copy=made]")
    g.wait_for_timeout(100)
    check("when it cannot, it says so and selects the text", says.inner_text().startswith("Not copied") and "An example" in g.evaluate("String(getSelection())"))

    g.goto(URL + "#setup")
    g.reload()
    check("help in a settings table is tied to its control", g.evaluate("document.getElementById(document.querySelector('#n').getAttribute('aria-describedby')).textContent") == "From 1 to 9.")
    g.evaluate("""() => { const html = '<!doctype html>' + document.documentElement.outerHTML.replace(/ data-ak="ready"/, '').replace('From 1 to 9.</p></td></tr>', '$&<tr><th>Three</th><td><input id=t1 aria-describedby=own><input type=hidden id=t2><label><input type=checkbox id=t3></label><p class=description id=own>Own</p><p class=description>Two</p><p class=description hidden>Off</p><div role=status><p class=description>On</p></div></td></tr>'); document.open(); document.write(html); document.close(); }""")
    g.wait_for_selector("#t1", state="attached")
    g.wait_for_function("document.documentElement.dataset.ak === 'ready'")
    check("its own help stays first, what comes and goes stays out", g.evaluate("['t1', 't2', 't3'].map(i => (document.getElementById(i).getAttribute('aria-describedby') || '').split(' ').filter(Boolean).map(d => document.getElementById(d).textContent).join())") == ["Own,Two", "", ""])

    # The ring lies on the border of a white part, so there is one line. A blue button keeps a gap.
    ring = """(sel) => { const n = document.querySelector(sel); n.focus({ focusVisible: true }); const s = getComputedStyle(n); return [s.outlineStyle, s.outlineWidth, s.outlineOffset]; }"""
    g.goto(URL)
    g.evaluate("""document.querySelector('.ak-top').insertAdjacentHTML('afterend', '<p id="rings"><button type="button" class="button">White</button> <button type="button" class="button button-primary">Blue</button> <input type="text"> <select><option>One</option></select> <input type="checkbox" checked></p><div class="ak-choices" id="cards"><label class="ak-choice"><input type="radio" name="ring"><span><b>One</b></span></label><label class="ak-choice"><input type="radio" name="ring" checked><span><b>Two</b></span></label></div>')""")
    one = ["solid", "2px", "-1px"]
    check("one line around a white button, a field and a list", all(g.evaluate(ring, "#rings " + n) == one for n in (".button:not(.button-primary)", "[type=text]", "select")))
    check("a gap around a blue button", g.evaluate(ring, "#rings .button-primary") == ["solid", "2px", "2px"])
    check("a soft ring that touches a tick box", g.evaluate(ring, "#rings [type=checkbox]") == ["solid", "3px", "0px"])
    g.evaluate(ring, "#cards input:checked")
    card = g.evaluate("(() => { const s = getComputedStyle(document.activeElement.closest('.ak-choice')); return [s.outlineStyle, s.outlineOffset, getComputedStyle(document.activeElement).outlineColor]; })()")
    check("one ring for a choice, around the card", card == ["solid", "0px", "rgba(0, 0, 0, 0)"])
    if len(sys.argv) > 1:
        for n, sel in (("white", "#rings .button:not(.button-primary)"), ("blue", "#rings .button-primary"), ("field", "#rings [type=text]"), ("tick", "#rings [type=checkbox]"), ("choice", "#cards input:checked"), ("choice-off", "#cards input:not(:checked)")):
            g.evaluate(ring, sel)
            box = g.locator("#rings").bounding_box()
            g.screenshot(path=f"{sys.argv[1]}/ring-{n}.png", clip={"x": box["x"] - 8, "y": box["y"] - 8, "width": 760, "height": 130})

    # Two screens on one page, and a second copy of the script.
    g.goto(URL)
    g.evaluate("""() => { const w = document.querySelector('.wrap.ak'); const n = w.cloneNode(true); n.dataset.akName = 'other';
        n.querySelectorAll('[id]').forEach(e => e.id = 'b-' + e.id); n.querySelectorAll('.ak-tabs a').forEach(a => a.href = '#b-' + a.hash.slice(1));
        const html = '<!doctype html>' + document.documentElement.outerHTML.replace(/ data-ak="ready"/, '').replace('</body>', n.outerHTML + '<script src="../kit/kit.js"></' + 'script></body>'); document.open(); document.write(html); document.close(); }""")
    g.wait_for_selector("#b-overview")
    g.wait_for_function("document.documentElement.dataset.ak === 'ready'")
    g.click(".wrap.ak >> nth=1 >> text=Settings")
    check("one screen leaves the other alone", seen("#overview") and seen("#b-setup") and not seen("#setup"))
    g.locator("[aria-controls=r1]").first.click()
    check("a second copy of the script does not undo a click", seen("#r1"))
    check("no errors", not errors or print(errors))

    g.goto(URL)
    g.reload()
    g.evaluate("document.querySelector('[data-ak-open=ask-1]').insertAdjacentHTML('afterend', '<button type=button class=\"button button-primary\" data-ak-open=ask-1 id=blue>Go</button>')")
    ground = lambda: g.evaluate("(() => { const b = document.querySelector('#blue'); b.style.transition = 'none'; return getComputedStyle(b).backgroundColor; })()")  # noqa: E731
    first = ground()
    g.evaluate("document.querySelector('#blue').click()")
    check("the blue button that opened a question is white while it is open", first == "rgb(37, 99, 235)" and ground() == "rgb(255, 255, 255)")

    # A form that stays on the page, a save without a new one, a row in another tab, and the first field of some.
    g.goto(URL + "#setup")
    g.reload()
    g.evaluate("""() => { window.stop = (e) => e.preventDefault(); document.addEventListener('submit', stop); }""")
    def busy():
        return g.evaluate("[document.querySelector('form').hasAttribute('data-ak-sent'), document.querySelector('.ak-savebar .button').getAttribute('aria-busy')]")

    g.click("text=Save settings")
    check("a form that a script on the document keeps here is not locked", busy() == [False, None])
    g.click("[data-ak-to-part=limits]")
    g.fill("#n", "7")
    g.evaluate("document.querySelector('form').dispatchEvent(new CustomEvent('ak:saved'))")
    check("after a save without a new page nothing is unsaved", seen("[data-ak-saved]") and not seen("[data-ak-changed]"))
    g.fill("#n", "5")
    check("and the value from before it is a change", seen("[data-ak-changed]"))
    g.fill("#n", "7")
    check("and the saved one is none", seen("[data-ak-saved]") and not seen("[data-ak-changed]"))
    g.evaluate("""() => { document.removeEventListener('submit', stop); const f = document.querySelector('form'); f.target = 'file'; f.dataset.akStays = ''; document.body.insertAdjacentHTML('beforeend', '<iframe name=file hidden></iframe>'); }""")
    g.click("text=Save settings")
    check("a form that is answered with a file is on its way", busy() == [True, "true"])
    g.wait_for_timeout(4200)
    check("and can be sent again", busy() == [False, None])
    g.click("text=Save settings")
    g.fill("#n", "8")
    g.wait_for_timeout(4200)
    before = len(asked)
    g.evaluate("location.reload()")
    g.wait_for_timeout(400)
    check("what was typed while the file came is asked about", len(asked) == before + 1 and g.locator("#n").input_value() == "8")
    g.fill("#n", "7")
    g.evaluate("""() => { document.querySelector('.ak-section:not(.is-closed)').insertAdjacentHTML('beforeend', '<a href="#row-2" data-ak-to-row id=far>x</a><button type=button data-ak-open=few id=more>x</button><div class=ak-extra id=few><input type=hidden><input disabled><input id=real></div>'); }""")
    g.click("#more")
    check("fields that open skip what nobody can type in", g.evaluate("document.activeElement.id") == "real")
    g.click("#far")
    check("a link opens a row in another tab", seen("#r2") and not seen("#setup") and g.locator(".ak-tabs [aria-current]").inner_text() == "Overview")
    g.evaluate("""() => { document.querySelector('[data-ak-part=limits]').insertAdjacentHTML('beforeend', '<div class=ak-row id=deep><div class=ak-main><button type=button class=ak-caret></button></div><div class=ak-detail>In</div></div>'); document.querySelector('[data-ak-to-part=general]').click(); location.hash = '#deep'; }""")
    g.wait_for_timeout(100)
    check("an address opens one in a closed part", seen("#deep .ak-detail") and seen("#n"))

    # Two versions on a page: the first one runs, and a newer one says that it does not.
    said = []
    g.on("console", lambda m: said.append(m.text))
    again = "() => new Promise((done) => { const s = document.createElement('script'); s.src = '../kit/kit.js?' + Math.random(); s.onload = done; document.head.append(s); })"
    g.evaluate(again)
    check("a second copy of the same version says nothing", not said)
    g.evaluate("document.documentElement.dataset.akVersion = '0.5.9'")
    g.evaluate(again)
    check("a newer copy says that an older one runs", len(said) == 1 and "0.5.9" in said[0])
    g.evaluate("document.documentElement.dataset.akVersion = '0.10.0'")
    g.evaluate(again)
    check("an older copy says nothing", len(said) == 1)

    # Right to left: every part stands where a mirror would show it.
    place = """(rtl) => { const all = innerWidth; return ['.ak-top h1', '.ak-top .ak-actions', '.ak-state', '.ak-kv dt', '.ak-kv dd', '.ak-pill.is-wait', '.ak-when', '.ak-caret', '.ak-mark', '.ak-tick'].map((s) => { const r = document.querySelector(s).getBoundingClientRect(); return Math.round(rtl ? all - r.right : r.left); }); }"""
    sides = """() => { const s = (q, p) => getComputedStyle(document.querySelector(q), p); return [s('.wrap.ak').marginRight, s('select').paddingLeft, s('.ak-table th').textAlign, s('.form-table th').textAlign, s('.ak-switch', '::before').right, s('.ak-code').direction]; }"""
    for w in (1280, 390):
        g.set_viewport_size({"width": w, "height": 900})
        g.goto(URL)
        g.reload()
        ltr = g.evaluate(place, False)
        g.evaluate("document.documentElement.dir = 'rtl'")
        check(f"right to left is the mirror of left to right in {w} px", g.evaluate(place, True) == ltr)
        check(f"and nothing sticks out in {w} px", g.evaluate("document.documentElement.scrollWidth <= innerWidth"))
    g.evaluate("document.querySelector('style').remove()")  # The demo page sets the outer space of the screen itself.
    check("the space at the menu, the room of a list, the sides of a table and a switch are mirrored too", g.evaluate(sides) == ["-10px", "30px", "start", "start", "19px", "ltr"])

    # A Windows contrast theme: what was only a background or a shadow is there. A screenshot of Playwright drops the forced colors, so this reads the styles.
    f = b.new_context(forced_colors="active", viewport={"width": 1280, "height": 900}).new_page()
    f.goto(URL + "#setup")
    f.reload()
    look = f.evaluate("""() => { const s = (q, p) => getComputedStyle(document.querySelector(q), p); const page = s('.wrap.ak').backgroundColor;
        const on = [s('.ak-switch').backgroundColor, s('.ak-switch', '::before').backgroundColor]; document.querySelector('.ak-switch').click(); document.querySelector('.ak-switch').style.transition = 'none';
        return { page, on, off: [s('.ak-switch').borderTopWidth, s('.ak-switch', '::before').backgroundColor], caret: s('.ak-caret', '::before').backgroundColor, mark: s('.ak-mark', '::before').backgroundColor, net: s('.ak-net').backgroundColor,
            tab: s('.ak-tabs [aria-current]').borderBottomWidth, part: s('.ak-sections [aria-pressed=true]').borderTopWidth, other: s('.ak-sections [aria-pressed=false]').borderTopWidth, card: s('.ak-box').borderTopWidth }; }""")
    check("a contrast theme shows a switch, and whether it is on", look["on"][0] not in (look["page"], look["on"][1]) and look["off"][0] == "1px" and look["off"][1] != look["page"])
    check("and arrows, icons and logos", look["page"] not in (look["caret"], look["mark"], look["net"]))
    check("and the open tab, the open part and the edge of a card", [look["tab"], look["part"], look["other"], look["card"]] == ["3px", "2px", "0px", "1px"])
    check("no errors in all of it", not errors or print(errors))

    for w in (320, 375, 768, 1000, 1280):
        g.set_viewport_size({"width": w, "height": 900})
        g.goto(URL + "#setup")
        g.reload()
        more = "['One more part', 'And another one', 'The last of them'].forEach((t, i) => document.querySelector('.ak-sections').insertAdjacentHTML('beforeend', `<button type=button class=ak-seg-item data-ak-to-part=x${i}>${t}</button>`))"
        g.evaluate(more)
        out = g.evaluate("(() => { const s = document.querySelector('.ak-sections').getBoundingClientRect(); return [...document.querySelectorAll('.ak-sections .ak-seg-item')].filter((e) => { const r = e.getBoundingClientRect(); return r.right > s.right + 1 || r.bottom > s.bottom + 1; }).length; })()")
        check(f"every part of the settings shows in {w} px", out == 0)
        low = g.evaluate("(() => { const high = innerWidth > 782 ? 36 : 44; return [...document.querySelectorAll('.ak-section:not(.is-closed) .form-table td > label')].filter((e) => e.offsetHeight < high).length; })()")
        check(f"words beside a tick box are high enough in {w} px", low == 0)
        for tab in ("overview", "results", "setup"):
            g.goto(URL + "#" + tab)
            g.reload()
            over = g.evaluate("[...document.querySelectorAll('.ak *')].filter(e=>e.offsetParent&&!e.closest('.ak-scroll,.ak-seg,.ak-sections,.ak-tabs,.screen-reader-text')&&e.getBoundingClientRect().right>(e.closest('.ak-box,.ak-need,.ak-now')||document.body).getBoundingClientRect().right+1).length")
            check(f"{tab} fits in {w} px", over == 0)
            if len(sys.argv) > 1:
                g.screenshot(path=f"{sys.argv[1]}/kit-{w}-{tab}.png", full_page=True)
    label = g.evaluate("getComputedStyle(document.querySelector('.ak-stack td'),'::before').content")
    check("a wide screen shows no labels in the cells", label in ("none", "normal"))
    n = b.new_context(java_script_enabled=False).new_page()
    n.goto(URL)
    check("without JavaScript a row's title keeps the wide column", n.evaluate("document.querySelector('.ak-row .ak-body').offsetWidth") > 400)
    check("without JavaScript everything shows", all(n.locator(s).is_visible() for s in ("#overview", "#results", "#setup", "#r1", "[data-ak-part=limits]", "#ask-1", "#new-key", ".ak-chosen .button")) and n.locator(".ak-needs-script:visible").count() == 0)
    b.close()
print(f"\n{bad} FAILED" if bad else "\nAll passed")
sys.exit(1 if bad else 0)

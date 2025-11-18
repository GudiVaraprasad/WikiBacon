# 🥓 WikiBacon

*Find the most gloriously **unconnected** idea on Wikipedia.*

WikiBacon is a terminal game: start from a random article, pick a destination, and the engine finds a **valid clickable path** between them. The **longer** your path, the higher your score.

## ✨ What’s cool

* **True random** start pages (no more Python bias)
* **Fast & verified** paths via directed bi-search (links ➜ forward, **backlinks** ➜ backward)
* **Zero noise**: HTML parser warnings suppressed
* **Smart caching** with `requests-cache` (fresh for random, cached for pages)
* **Friendly input**: `?term` search, `/random`, `/help`

## 🚀 Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # or: pip install wikipedia beautifulsoup4 lxml requests-cache
python main.py
```

## 🎮 How to play

* Hit **Enter** to start.
* You’ll see the start page and the computer’s page.
* At the prompt:

  * Type a title (`Jet engine`)
  * `?guitar` to search & pick
  * `/random` to let the game choose
  * `/help` for tips
* Longest **edge count** wins.

## ⚙️ Options

```bash
python main.py --timeout 35 --max-depth 6 --max-workers 16
```

Tweak for tougher pairs or slower networks.

## 🧠 How it works (tiny)

* Forward frontier expands **outgoing links** from articles.
* Backward frontier expands **incoming links** using the MediaWiki **backlinks** API.
* When both meet, we reconstruct a **real** path and double-check every hop.

> Design choice: we don’t promise the *shortest* path—just a **good, valid** one, quickly.

## 🤝 Credits

Built on Wikipedia content; not affiliated with Wikimedia. Please support them: [https://donate.wikimedia.org](https://donate.wikimedia.org)

---

PRs welcome. Have fun finding weird connections!

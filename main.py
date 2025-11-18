# main.py
from __future__ import annotations

from wiki import get_page, find_short_path
from wikibacon.random_page import get_random_title
import wikipedia
import random
import textwrap

HELP_TEXT = textwrap.dedent("""
Type a Wikipedia article title, or use:
  • ?term      → search and pick from suggestions (e.g., ?guitar)
  • /random    → let the game pick a good random page for you
  • /help      → show this help
(Press Enter with no text to also pick a random page.)
""")

SAMPLE_IDEAS = [
    "Jet engine", "Byzantine Empire", "CRISPR", "Quicksort", "Oleic acid",
    "International Space Station", "Surrealism", "Pythagorean theorem",
    "Basalt", "World Chess Championship 1972",
]

def _search_and_choose(term: str) -> str | None:
    """Return a chosen title from wikipedia.search, or None if nothing chosen."""
    results = wikipedia.search(term, results=8)
    if not results:
        print("No matches. Try a different query.")
        return None
    print("\nMatches:")
    for i, t in enumerate(results, 1):
        print(f"  {i}. {t}")
    sel = input("Pick 1-{} (Enter=1): ".format(len(results))).strip()
    idx = int(sel) - 1 if sel.isdigit() and 1 <= int(sel) <= len(results) else 0
    return results[idx]

def prompt_user_page(start_title: str, computer_title: str) -> str:
    """Guide the user to a valid destination title with help/search/random."""
    print("\nTip: type ?term to search, /random for a random pick, or /help for help.")
    print("What would you like your page to be?")
    while True:
        raw = input("> ").strip()

        if not raw:
            # Enter → random
            return get_random_title(avoid=[start_title, computer_title])

        cmd = raw.lower()
        if cmd == "/help":
            print(HELP_TEXT)
            # Show a few example ideas to spark “far” thoughts
            ideas = random.sample(SAMPLE_IDEAS, k=min(6, len(SAMPLE_IDEAS)))
            print("Examples you can paste:", ", ".join(ideas))
            continue

        if cmd == "/random":
            return get_random_title(avoid=[start_title, computer_title])

        if raw.startswith("?"):
            q = raw[1:].strip()
            if not q:
                print("Type like: ?guitar  or  ?roman empire")
                continue
            chosen = _search_and_choose(q)
            if chosen:
                return chosen
            else:
                continue

        # Plain title typed
        return raw

def main() -> None:
    print("\n\n🥓 Welcome to WikiBacon! 🥓\n")
    print("In this game, we start from a random Wikipedia page, and then we compete to see who can name a page that is *farthest away* from the original page.\n")
    print("Ready to play? Hit Enter to start, or type 'q' to quit")
    cmd = input().strip()
    if cmd.lower() == "q":
        return

    while True:
        # True-random start & computer pages (no bias, no seed)
        start_title = get_random_title()
        start_page = get_page(start_title)
        print(f"The starting page is: {start_page.title}\n")
        print(f"Summary: {start_page.summary[:500]}...\n")

        computer_title = get_random_title(avoid=[start_page.title])
        computer_page = get_page(computer_title)
        print(f"The computer's page is: {computer_page.title}\n")
        print(f"Summary: {computer_page.summary[:500]}...\n")

        # User page (fallback to a random that avoids start+computer):
        ### This was my previous version but I wanted to add more interactivity from user point of view.
        # print("What would you like your page to be page?")
        # user_input = input().strip()
        # if not user_input:
        #     user_input = get_random_title(avoid=[start_page.title, computer_page.title])
        # user_page = get_page(user_input)

        # User page (search/help/random aware)
        user_title = prompt_user_page(start_page.title, computer_page.title)
        user_page = get_page(user_title)

        print(f"Your page is: {user_page.title}\n")
        print(f"Summary: {user_page.summary[:500]}...\n")

        print("Calculating Bacon paths...\n")

        computer_path = find_short_path(start_page, computer_page)
        print("Computer's path:")
        print(" -> ".join(computer_path))
        # print(f"Length: {len(computer_path)}\n")
        print(f"Length: {len(computer_path)-1}\n") # showing edge count score

        user_path = find_short_path(start_page, user_page)
        print("Your path:")
        print(" -> ".join(user_path))
        # print(f"Length: {len(user_path)}\n")
        print(f"Length: {len(user_path)-1}\n") # showing edge count score

        if len(computer_path) > len(user_path):
            print("I win!")
        elif len(computer_path) < len(user_path):
            print("You win!")
        else:
            print("It's a tie!")

        print("\n\nPlay again? Hit Enter for another round, or type 'q' to quit")
        cmd = input().strip()
        if cmd.lower() == "q":
            print("\n🥓 Thanks for playing! 🥓\n")
            print("WikiBacon is not affiliated with Wikipedia or the Wikimedia Foundation. To donate to Wikipedia and support their vision of an open internet that makes games like this possible, please visit https://donate.wikimedia.org/\n")
            return


if __name__ == "__main__":
    main()

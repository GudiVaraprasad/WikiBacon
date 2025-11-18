# WikiBacon

🥓 WikiBacon is a game to find ideas that are as *unconnected* as possible. We start by picking a random Wikipedia page. Then each player picks a destination page, and the computer searches to find a path from the start page to their destination. The player with the longest path wins. So if the start page is "apple" and you pick "fruit," you will score very low, but "jet engine" or "Second French Republic" may score higher.

This repository contains a playable implementation of WikiBacon that runs but has some significant issues that need to be addressed. Your task is to work through some of the TODOs listed below.

## Setup

We always recommend setting up a virtual environment so that installing any dependencies doesn't affect your local system. Totally optional of course, sice we have no way of checking:
```bash
pyenv local 3.13
```
Install dependencies
```bash
pip3 install -r requirements.txt
```
Run the game
```bash
python main.py
```
Run the tests
```bash
pytest
```
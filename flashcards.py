#!/usr/bin/env python3
"""Clinical Facial Analysis - Medical Aesthetic English Flashcards.

Simple zero-dependency CLI for adding and reviewing terminology cards
with basic spaced repetition and progress tracking.
"""

import json
import os
import random
import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path

DATA_FILE = Path(__file__).parent / "flashcards.json"
ANSI = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "cyan": "\033[36m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "red": "\033[31m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
}


def c(text, color):
    return f"{ANSI.get(color, '')}{text}{ANSI['reset']}"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def parse_iso(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None


def load_deck():
    if not DATA_FILE.exists():
        return {"version": 1, "cards": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "cards" not in data:
            data["cards"] = []
        return data
    except Exception as e:
        print(c(f"Error loading deck: {e}", "red"))
        return {"version": 1, "cards": []}


def save_deck(deck):
    tmp = DATA_FILE.with_suffix(".json.tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(deck, f, indent=2, ensure_ascii=False)
        tmp.replace(DATA_FILE)
    except Exception as e:
        print(c(f"Error saving deck: {e}", "red"))


def get_card_by_id(deck, card_id):
    for c in deck["cards"]:
        if c["id"] == card_id:
            return c
    return None


def add_card(deck):
    clear_screen()
    print(c("Add New Card", "bold") + "  •  Medical Aesthetic English\n")
    try:
        front = input("Front (term / concept): ").strip()
    except EOFError:
        print(c("Cancelled.", "dim"))
        return
    if not front:
        print(c("Cancelled.", "dim"))
        return
    print("\nBack (definition / note). Use a single line or short paragraph:")
    try:
        back = input("> ").strip()
    except EOFError:
        print(c("Cancelled.", "dim"))
        return
    if not back:
        print(c("Cancelled.", "dim"))
        return
    try:
        tags_raw = input("\nTags (comma-separated, e.g. periorbital,analysis): ").strip()
    except EOFError:
        tags_raw = ""
    tags = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []

    card = {
        "id": str(uuid.uuid4()),
        "front": front,
        "back": back,
        "tags": tags,
        "created": now_iso(),
        "last_reviewed": None,
        "interval_days": 1,
        "ease": 2.5,
        "reviews": 0,
    }
    deck["cards"].append(card)
    save_deck(deck)
    print(c("\n✓ Card added.", "green"))


def due_cards(deck):
    today = datetime.now().date()
    due = []
    new_cards = []
    for card in deck["cards"]:
        if card["last_reviewed"] is None:
            new_cards.append(card)
            continue
        lr = parse_iso(card["last_reviewed"])
        if not lr:
            new_cards.append(card)
            continue
        due_date = (lr.date() + timedelta(days=card.get("interval_days", 1)))
        if due_date <= today:
            due.append(card)
    # Mix: prioritize due, then some new
    random.shuffle(due)
    random.shuffle(new_cards)
    return due + new_cards


def update_card_after_review(card, quality):
    """Light SM-2 style update. quality: 1 (again) .. 4 (easy)"""
    card["reviews"] = card.get("reviews", 0) + 1
    card["last_reviewed"] = now_iso()

    ease = card.get("ease", 2.5)
    interval = card.get("interval_days", 1)

    if quality < 3:
        interval = 1
        ease = max(1.3, ease - 0.2)
    else:
        if interval == 0 or card["reviews"] == 1:
            interval = 1
        else:
            interval = max(1, int(round(interval * ease)))
        ease = ease + (0.1 - (4 - quality) * 0.05)
        ease = max(1.3, min(2.8, ease))

    card["ease"] = round(ease, 2)
    card["interval_days"] = interval


def review_session(deck):
    clear_screen()
    due = due_cards(deck)
    if not due:
        print(c("No cards due right now. Add more or review again later!", "yellow"))
        try:
            try:
                input("\nPress Enter to return to menu...")
            except EOFError:
                return
        except EOFError:
            return
        return

    print(c("Review Session", "bold") + f"  •  {len(due)} cards\n")
    print(c("Rate each card after seeing the back:", "dim"))
    print("  1 = Again   2 = Hard   3 = Good   4 = Easy   q = quit session early\n")

    reviewed = 0
    for card in due[:20]:  # cap session length
        clear_screen()
        print(c("━" * 60, "dim"))
        print(c("FRONT", "cyan") + f"  ({card.get('reviews', 0)} reviews)")
        print(c(card["front"], "bold"))
        print(c("━" * 60, "dim"))

        try:
            input(c("\n[Enter] to flip →", "dim"))
        except EOFError:
            print(c("\nSession ended early.", "yellow"))
            save_deck(deck)
            return

        print("\n" + c("BACK", "green"))
        print(card["back"])
        if card.get("tags"):
            print(c("  tags: " + ", ".join(card["tags"]), "magenta"))

        while True:
            try:
                choice = input(c("\nRate (1-4) or q: ", "yellow")).strip().lower()
            except EOFError:
                choice = "q"
            if choice == "q":
                print(c("\nSession ended early. Progress saved.", "yellow"))
                save_deck(deck)
                return
            if choice in ("1", "2", "3", "4"):
                quality = int(choice)
                break
            print(c("Please enter 1, 2, 3, 4 or q.", "red"))

        update_card_after_review(card, quality)
        reviewed += 1
        print(c(f"✓ Updated (next in ~{card['interval_days']} days)", "green"))

    save_deck(deck)
    print(c(f"\nSession complete. {reviewed} cards reviewed.", "green"))
    try:
        try:
            input("Press Enter to return to menu...")
        except EOFError:
            return
    except EOFError:
        return


def list_cards(deck):
    clear_screen()
    cards = deck["cards"]
    if not cards:
        print(c("No cards yet. Use 'Add new card' to get started.", "yellow"))
        try:
            input("\nPress Enter...")
        except EOFError:
            return
        return

    print(c(f"All Cards ({len(cards)})", "bold") + "\n")
    for i, card in enumerate(sorted(cards, key=lambda x: x["front"].lower()), 1):
        tags = c("  [" + ", ".join(card["tags"]) + "]", "magenta") if card.get("tags") else ""
        due = ""
        if card["last_reviewed"]:
            lr = parse_iso(card["last_reviewed"])
            if lr:
                next_d = lr.date() + timedelta(days=card.get("interval_days", 1))
                due = f"  due {next_d}"
        print(f"{i:2}. {card['front']}{tags}{due}")
        print(c(f"    {card['back'][:90]}{'...' if len(card['back']) > 90 else ''}", "dim"))
    print()
    try:
        input("Press Enter to return...")
    except EOFError:
        return


def show_stats(deck):
    clear_screen()
    cards = deck["cards"]
    if not cards:
        print(c("No data yet.", "yellow"))
        try:
            input("\nPress Enter...")
        except EOFError:
            return
        return

    total = len(cards)
    reviewed = sum(1 for c in cards if c.get("reviews", 0) > 0)
    total_reviews = sum(c.get("reviews", 0) for c in cards)
    due_now = len([c for c in due_cards(deck) if c.get("last_reviewed")])

    print(c("Progress", "bold"))
    print(f"  Total cards:      {total}")
    print(f"  Cards reviewed:   {reviewed}")
    print(f"  Total reviews:    {total_reviews}")
    print(f"  Due right now:    {due_now}")

    # simple tag breakdown
    tag_count = {}
    for card in cards:
        for t in card.get("tags", []):
            tag_count[t] = tag_count.get(t, 0) + 1
    if tag_count:
        print("\n  By tag:")
        for tag, count in sorted(tag_count.items(), key=lambda x: -x[1])[:8]:
            print(f"    {tag}: {count}")

    print()
    try:
        try:
            input("Press Enter...")
        except EOFError:
            return
    except EOFError:
        return


def search_cards(deck):
    clear_screen()
    q = input("Search term or tag: ").strip().lower()
    if not q:
        return
    results = []
    for card in deck["cards"]:
        if q in card["front"].lower() or q in card["back"].lower() or any(q in t.lower() for t in card.get("tags", [])):
            results.append(card)
    if not results:
        print(c("No matches.", "yellow"))
        try:
            input("\nPress Enter...")
        except EOFError:
            return
        return
    print(c(f"\n{len(results)} match(es):\n", "bold"))
    for card in results:
        print(c(card["front"], "cyan"))
        print("  " + card["back"][:120])
        print()
    try:
        try:
            input("Press Enter...")
        except EOFError:
            return
    except EOFError:
        return


def seed_examples(deck):
    examples = [
        {
            "front": "Frankfort horizontal plane",
            "back": "Standard reference plane in facial analysis: line from the superior margin of the external auditory canal to the inferior orbital rim (porion to orbitale).",
            "tags": ["analysis", "reference-planes"],
        },
        {
            "front": "Facial thirds",
            "back": "The face is classically divided into three equal vertical thirds: trichion to glabella, glabella to subnasale, and subnasale to menton.",
            "tags": ["proportions", "analysis"],
        },
        {
            "front": "Negative vector",
            "back": "In periorbital analysis: the anterior cornea lies anterior to the infraorbital rim (globe prominence). Often associated with higher risk of lower lid malposition after blepharoplasty.",
            "tags": ["periorbital", "vector"],
        },
        {
            "front": "Positive canthal tilt",
            "back": "The lateral canthus is positioned slightly superior to the medial canthus. Desirable youthful aesthetic; negative tilt can appear tired or aged.",
            "tags": ["periorbital", "canthus"],
        },
        {
            "front": "Nasolabial angle",
            "back": "Angle formed by the columella and the upper lip. Ideal range often cited 90–110° in males, 100–120° in females (varies by ethnicity and preference).",
            "tags": ["nasal", "analysis"],
        },
        {
            "front": "Alar-columellar relationship",
            "back": "The ideal relationship where the columella shows a slight arc below the alar rim on lateral view (2–3 mm). Important in rhinoplasty assessment.",
            "tags": ["nasal", "rhinoplasty"],
        },
        {
            "front": "Midface vector",
            "back": "Assessment of maxillary projection relative to the globe. Negative midface vector contributes to tear trough deformity and aged appearance.",
            "tags": ["midface", "vector"],
        },
        {
            "front": "Brow position",
            "back": "Ideal female brow: tail of brow lies above the lateral canthus and supraorbital rim; head begins at the medial canthus line. Ptosis or hooding alters perceived eye shape.",
            "tags": ["brow", "periorbital"],
        },
        {
            "front": "Scleral show",
            "back": "Visible sclera between the lower lid margin and the limbus in primary gaze. May indicate lower lid laxity, negative vector, or post-blepharoplasty retraction.",
            "tags": ["periorbital", "lid"],
        },
        {
            "front": "Marionette lines",
            "back": "Vertical creases extending from the oral commissures downward along the chin. Result from volume loss, ptosis of soft tissue, and mandibular ligament.",
            "tags": ["lower-face", "aging"],
        },
    ]
    for ex in examples:
        card = {
            "id": str(uuid.uuid4()),
            "front": ex["front"],
            "back": ex["back"],
            "tags": ex["tags"],
            "created": now_iso(),
            "last_reviewed": None,
            "interval_days": 1,
            "ease": 2.5,
            "reviews": 0,
        }
        deck["cards"].append(card)
    save_deck(deck)
    print(c(f"✓ Seeded {len(examples)} example cards from facial analysis terminology.", "green"))


def main_menu(deck):
    while True:
        clear_screen()
        total = len(deck["cards"])
        due = len([c for c in due_cards(deck) if c.get("last_reviewed") is not None]) + sum(1 for c in deck["cards"] if c["last_reviewed"] is None)
        header = c("Clinical Facial Analysis", "bold") + "  •  " + c("Medical Aesthetic English", "cyan")
        print(f"{header}\n")
        print(f"  Cards: {total}   Due / new: {due}\n")
        print("  1. Review due cards")
        print("  2. Add new card")
        print("  3. List all cards")
        print("  4. Search cards")
        print("  5. Show progress stats")
        print("  6. Quit\n")

        try:
            choice = input(c("Choice (1-6): ", "yellow")).strip()
        except EOFError:
            choice = "6"
        if choice == "1":
            review_session(deck)
        elif choice == "2":
            add_card(deck)
        elif choice == "3":
            list_cards(deck)
        elif choice == "4":
            search_cards(deck)
        elif choice == "5":
            show_stats(deck)
        elif choice == "6":
            save_deck(deck)
            print(c("\nProgress saved. Goodbye!", "green"))
            break
        else:
            print(c("Invalid choice.", "red"))
            try:
                input("Press Enter...")
            except EOFError:
                break


def run():
    deck = load_deck()

    if not deck["cards"]:
        print(c("No cards found.", "yellow"))
        try:
            seed = input("Seed with 10 starter Medical Aesthetic English terms? (y/n): ").strip().lower()
        except EOFError:
            seed = "n"
        if seed == "y":
            seed_examples(deck)
        else:
            print(c("Starting with empty deck. You can add cards manually.", "dim"))

    try:
        main_menu(deck)
    except (KeyboardInterrupt, EOFError):
        save_deck(deck)
        print(c("\n\nSaved. Interrupted.", "yellow"))
        sys.exit(0)


if __name__ == "__main__":
    run()

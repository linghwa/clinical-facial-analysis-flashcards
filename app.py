#!/usr/bin/env python3
"""
Clinical Facial Analysis - Medical Aesthetic English Flashcards
Streamlit Web Version (mobile-friendly)

Replaces the CLI with a beautiful, modern web UI while preserving
100% compatibility with the existing flashcards.json format and
spaced repetition logic.
"""

import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

# =============================================================================
# CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Clinical Facial Analysis • Flashcards",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATA_FILE = Path(__file__).parent / "flashcards.json"

# Nice color palette for medical/education feel
COLORS = {
    "primary": "#0F766E",      # Teal
    "secondary": "#134E4A",    # Dark teal
    "accent": "#14B8A6",       # Bright teal
    "again": "#DC2626",        # Red
    "hard": "#F59E0B",         # Amber
    "good": "#3B82F6",         # Blue
    "easy": "#10B981",         # Emerald
    "card_bg": "#FFFFFF",
    "text": "#1F2937",
}

# =============================================================================
# DATA LAYER (preserves exact same format as CLI)
# =============================================================================

def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def parse_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None


def load_deck() -> dict:
    if not DATA_FILE.exists():
        return {"version": 1, "cards": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "cards" not in data:
            data["cards"] = []
        return data
    except Exception as e:
        st.error(f"Error loading flashcards.json: {e}")
        return {"version": 1, "cards": []}


def save_deck(deck: dict) -> None:
    tmp = DATA_FILE.with_suffix(".json.tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(deck, f, indent=2, ensure_ascii=False)
        tmp.replace(DATA_FILE)
        st.session_state.last_saved = datetime.now().strftime("%H:%M:%S")
    except Exception as e:
        st.error(f"Failed to save: {e}")


def get_card(deck: dict, card_id: str) -> dict | None:
    for card in deck["cards"]:
        if card["id"] == card_id:
            return card
    return None


def due_cards(deck: dict) -> list[dict]:
    """Return list of cards that are due (or new), using the same logic as CLI."""
    today = datetime.now().date()
    due = []
    new_cards = []

    for card in deck["cards"]:
        if card.get("last_reviewed") is None:
            new_cards.append(card)
            continue
        lr = parse_iso(card.get("last_reviewed"))
        if not lr:
            new_cards.append(card)
            continue
        due_date = lr.date() + timedelta(days=card.get("interval_days", 1))
        if due_date <= today:
            due.append(card)

    random.shuffle(due)
    random.shuffle(new_cards)
    return due + new_cards


def update_card_after_review(card: dict, quality: int) -> None:
    """
    Light SM-2 scheduling. quality: 1=Again, 2=Hard, 3=Good, 4=Easy
    Same algorithm as the original CLI version.
    """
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


# =============================================================================
# CUSTOM STYLING (mobile-friendly + beautiful)
# =============================================================================

def inject_custom_css():
    st.markdown(
        """
        <style>
        /* Global tweaks */
        .main .block-container { padding-top: 1rem; padding-bottom: 2rem; }
        
        /* Nice header */
        .app-header {
            background: linear-gradient(90deg, #0F766E 0%, #134E4A 100%);
            color: white;
            padding: 1.25rem 1.5rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 15px rgba(15, 118, 110, 0.25);
        }
        .app-header h1 { margin: 0; font-size: 1.85rem; }
        .app-header p { margin: 0.25rem 0 0; opacity: 0.9; font-size: 0.95rem; }

        /* Flashcard container */
        .flashcard {
            background: white;
            border: 2px solid #E5E7EB;
            border-radius: 20px;
            padding: 2rem 1.75rem;
            min-height: 220px;
            box-shadow: 0 10px 25px -5px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.08);
            margin: 1rem 0;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }
        .flashcard-front {
            font-size: 1.35rem;
            line-height: 1.4;
            font-weight: 600;
            color: #111827;
        }
        .flashcard-back {
            font-size: 1.1rem;
            line-height: 1.55;
            color: #374151;
            border-top: 1px solid #E5E7EB;
            padding-top: 1.25rem;
            margin-top: 1rem;
        }
        .flashcard-label {
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            color: #0F766E;
            margin-bottom: 0.5rem;
        }

        /* Rating buttons - large and touch friendly */
        .stButton > button {
            width: 100%;
            height: 3.1rem;
            font-size: 1rem;
            font-weight: 600;
            border-radius: 14px;
            border: none;
            transition: all 0.1s ease;
        }
        .stButton > button:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
        .stButton > button:active { transform: scale(0.985); }

        /* Tag pills */
        .tag {
            display: inline-block;
            background: #E0F2F1;
            color: #0F766E;
            font-size: 0.75rem;
            padding: 2px 10px;
            border-radius: 9999px;
            margin: 2px 4px 2px 0;
            font-weight: 500;
        }

        /* Stats cards */
        .metric-card {
            background: white;
            border-radius: 16px;
            padding: 1rem 1.25rem;
            border: 1px solid #E5E7EB;
            box-shadow: 0 1px 3px rgb(0 0 0 / 0.05);
        }

        /* Mobile friendliness */
        @media (max-width: 768px) {
            .flashcard { padding: 1.5rem 1.25rem; min-height: 180px; }
            .flashcard-front { font-size: 1.15rem; }
        }

        /* Streamlit element tweaks */
        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 3rem;
            padding: 0 1.25rem;
            border-radius: 9999px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =============================================================================
# SESSION STATE HELPERS
# =============================================================================

def init_session_state(deck: dict):
    if "deck" not in st.session_state:
        st.session_state.deck = deck

    if "review_queue" not in st.session_state:
        st.session_state.review_queue = []
    if "current_card_id" not in st.session_state:
        st.session_state.current_card_id = None
    if "flipped" not in st.session_state:
        st.session_state.flipped = False
    if "session_count" not in st.session_state:
        st.session_state.session_count = 0
    if "last_saved" not in st.session_state:
        st.session_state.last_saved = None


def refresh_deck():
    """Reload from disk (useful after external edits)."""
    st.session_state.deck = load_deck()


def save_and_refresh():
    save_deck(st.session_state.deck)
    st.rerun()


# =============================================================================
# UI COMPONENTS
# =============================================================================

def render_header():
    st.markdown(
        """
        <div class="app-header">
            <h1>🧠 Clinical Facial Analysis</h1>
            <p>Medical Aesthetic English Flashcards • from <em>Clinical Facial Analysis</em> by Meneghini</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Small deployment notice
    if "streamlit" in st.__version__:
        st.caption("🌐 Running on Streamlit Community Cloud")


def render_review_tab(deck: dict):
    st.subheader("🧠 Review Session", divider="gray")

    col1, col2 = st.columns([3, 1])
    with col1:
        mode = st.radio(
            "Review mode",
            ["Due + New cards (recommended)", "All cards (shuffled)"],
            horizontal=True,
            label_visibility="collapsed",
        )

    with col2:
        if st.button("🔄 Reload from disk", width="stretch"):
            refresh_deck()
            st.rerun()

    # Start or continue session
    if not st.session_state.review_queue:
        if st.button("▶️ Start Review Session", type="primary", width="stretch"):
            if mode.startswith("Due"):
                queue = due_cards(deck)
            else:
                queue = deck["cards"][:]
                random.shuffle(queue)

            if not queue:
                st.warning("No cards available.")
                return

            st.session_state.review_queue = queue
            st.session_state.current_card_id = queue[0]["id"]
            st.session_state.flipped = False
            st.session_state.session_count = 0
            st.rerun()
    else:
        # Active session UI
        remaining = len(st.session_state.review_queue) - st.session_state.session_count
        progress = st.session_state.session_count / max(len(st.session_state.review_queue), 1)

        st.progress(progress, text=f"{st.session_state.session_count} / {len(st.session_state.review_queue)} reviewed in this session")

        current_card = get_card(deck, st.session_state.current_card_id)
        if not current_card:
            st.error("Current card not found. Ending session.")
            st.session_state.review_queue = []
            st.rerun()

        # === FLASHCARD ===
        st.markdown('<div class="flashcard">', unsafe_allow_html=True)
        st.markdown('<div class="flashcard-label">FRONT</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="flashcard-front">{current_card["front"]}</div>', unsafe_allow_html=True)

        if st.session_state.flipped:
            st.markdown('<div class="flashcard-back">', unsafe_allow_html=True)
            st.markdown(f"**Back:** {current_card['back']}")
            if current_card.get("tags"):
                tags_html = " ".join([f'<span class="tag">{t}</span>' for t in current_card["tags"]])
                st.markdown(tags_html, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Controls
        if not st.session_state.flipped:
            if st.button("👁️ Reveal Answer", type="primary", width="stretch"):
                st.session_state.flipped = True
                st.rerun()
        else:
            st.write("**How well did you know this?**")
            cols = st.columns(4)

            ratings = [
                (1, "Again", COLORS["again"]),
                (2, "Hard", COLORS["hard"]),
                (3, "Good", COLORS["good"]),
                (4, "Easy", COLORS["easy"]),
            ]

            for i, (quality, label, color) in enumerate(ratings):
                with cols[i]:
                    if st.button(label, key=f"rate_{quality}", width="stretch"):
                        update_card_after_review(current_card, quality)
                        st.session_state.session_count += 1

                        # Advance queue
                        queue = st.session_state.review_queue
                        idx = st.session_state.session_count

                        if idx >= len(queue):
                            # Session finished
                            save_deck(deck)
                            st.success(f"Session complete! You reviewed {st.session_state.session_count} cards.")
                            st.session_state.review_queue = []
                            st.session_state.current_card_id = None
                            st.session_state.flipped = False
                            st.balloons()
                            st.rerun()
                        else:
                            st.session_state.current_card_id = queue[idx]["id"]
                            st.session_state.flipped = False
                            save_deck(deck)
                            st.rerun()

            if st.button("⏹️ End Session Early", width="stretch"):
                save_deck(deck)
                st.session_state.review_queue = []
                st.session_state.current_card_id = None
                st.session_state.flipped = False
                st.rerun()

        # Quick info
        st.caption(f"Reviews: {current_card.get('reviews', 0)} • Next interval: ~{current_card.get('interval_days', 1)} day(s)")


def render_add_tab(deck: dict):
    st.subheader("➕ Add New Card", divider="gray")

    with st.form("add_card_form", clear_on_submit=True):
        front = st.text_input("Front (term or concept) *", placeholder="e.g. Negative vector")
        back = st.text_area(
            "Back (definition / explanation) *",
            height=120,
            placeholder="In periorbital analysis: the anterior cornea lies anterior to the infraorbital rim...",
        )
        tags_raw = st.text_input(
            "Tags (comma separated)",
            placeholder="periorbital, vector, analysis"
        )

        submitted = st.form_submit_button("💾 Save Card", type="primary", width="stretch")

        if submitted:
            if not front.strip() or not back.strip():
                st.error("Front and Back are required.")
            else:
                tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
                new_card = {
                    "id": str(uuid.uuid4()),
                    "front": front.strip(),
                    "back": back.strip(),
                    "tags": tags,
                    "created": now_iso(),
                    "last_reviewed": None,
                    "interval_days": 1,
                    "ease": 2.5,
                    "reviews": 0,
                }
                deck["cards"].append(new_card)
                save_deck(deck)
                st.success(f"✓ Card added: “{front.strip()}”")
                st.rerun()


def render_browse_tab(deck: dict):
    st.subheader("📋 Browse & Search", divider="gray")

    all_cards = deck["cards"]
    if not all_cards:
        st.info("No cards yet. Add some from the Add tab.")
        return

    # Filters
    search_term = st.text_input("🔍 Search in front or back", placeholder="nasolabial, vector, etc.")

    all_tags = sorted({tag for card in all_cards for tag in card.get("tags", [])})
    selected_tags = st.multiselect("Filter by tags", all_tags, default=[])

    # Apply filters
    filtered = []
    for card in all_cards:
        text = (card["front"] + " " + card["back"]).lower()
        if search_term and search_term.lower() not in text:
            continue
        if selected_tags and not any(t in card.get("tags", []) for t in selected_tags):
            continue
        filtered.append(card)

    st.caption(f"Showing {len(filtered)} of {len(all_cards)} cards")

    # Display cards
    for card in sorted(filtered, key=lambda x: x["front"].lower()):
        with st.container(border=True):
            cols = st.columns([5, 1])
            with cols[0]:
                st.markdown(f"**{card['front']}**")
                st.markdown(card["back"])

                if card.get("tags"):
                    tags_html = " ".join([f'<span class="tag">{t}</span>' for t in card["tags"]])
                    st.markdown(tags_html, unsafe_allow_html=True)

            with cols[1]:
                if st.button("🗑️ Delete", key=f"del_{card['id']}", type="secondary"):
                    deck["cards"] = [c for c in deck["cards"] if c["id"] != card["id"]]
                    save_deck(deck)
                    st.rerun()

                # Show due info
                if card.get("last_reviewed"):
                    lr = parse_iso(card["last_reviewed"])
                    if lr:
                        next_due = lr.date() + timedelta(days=card.get("interval_days", 1))
                        st.caption(f"Due: {next_due}")
                else:
                    st.caption("New card")


def render_stats_tab(deck: dict):
    st.subheader("📊 Progress & Statistics", divider="gray")

    cards = deck["cards"]
    if not cards:
        st.info("Add cards to see statistics.")
        return

    total = len(cards)
    reviewed = sum(1 for c in cards if c.get("reviews", 0) > 0)
    total_reviews = sum(c.get("reviews", 0) for c in cards)
    due_now = len(due_cards(deck))

    # Top metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Cards", total)
    m2.metric("Cards Reviewed", reviewed)
    m3.metric("Total Reviews", total_reviews)
    m4.metric("Due Right Now", due_now)

    # Tag distribution
    st.markdown("### Tag Distribution")
    tag_counts = {}
    for card in cards:
        for t in card.get("tags", []):
            tag_counts[t] = tag_counts.get(t, 0) + 1

    if tag_counts:
        tag_df = pd.DataFrame(
            sorted(tag_counts.items(), key=lambda x: -x[1]),
            columns=["Tag", "Count"]
        )
        st.bar_chart(tag_df.set_index("Tag"), height=280, width="stretch")
    else:
        st.caption("No tags yet.")

    # Recent activity
    st.markdown("### Recently Reviewed")
    recent = sorted(
        [c for c in cards if c.get("last_reviewed")],
        key=lambda x: x.get("last_reviewed", ""),
        reverse=True,
    )[:8]

    if recent:
        for c in recent:
            lr = parse_iso(c["last_reviewed"])
            due_in = (lr.date() + timedelta(days=c.get("interval_days", 1))).strftime("%b %d")
            st.markdown(f"- **{c['front']}** — next due ~{due_in} (reviews: {c.get('reviews', 0)})")
    else:
        st.caption("No reviews yet. Start a session in the Review tab!")


# =============================================================================
# MAIN APP
# =============================================================================

def main():
    inject_custom_css()
    render_header()

    # Load data
    deck = load_deck()
    init_session_state(deck)

    # Sidebar
    with st.sidebar:
        st.markdown("### Quick Stats")
        st.metric("Cards", len(st.session_state.deck["cards"]))
        due = len(due_cards(st.session_state.deck))
        st.metric("Due now", due)

        if st.session_state.last_saved:
            st.caption(f"Last saved: {st.session_state.last_saved}")

        st.divider()

        # === Data Management (Export / Import) ===
        st.markdown("### 💾 Data Management")

        # Export
        if st.session_state.deck["cards"]:
            export_data = json.dumps(st.session_state.deck, indent=2, ensure_ascii=False)
            st.download_button(
                label="⬇️ Export All Cards (JSON)",
                data=export_data,
                file_name="my_facial_analysis_flashcards.json",
                mime="application/json",
                width="stretch",
                help="Download your cards + progress. Safe to keep as backup."
            )
        else:
            st.caption("No cards to export yet.")

        st.markdown("**Import cards**")
        uploaded_file = st.file_uploader(
            "Upload JSON file",
            type=["json"],
            label_visibility="collapsed",
            help="Upload a file exported from this app."
        )

        if uploaded_file:
            try:
                file_content = uploaded_file.getvalue().decode("utf-8")
                imported = json.loads(file_content)
            except Exception as e:
                st.error(f"Could not read file: {e}")
                imported = None

            if imported and "cards" in imported:
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Replace All", width="stretch"):
                        st.session_state.deck = imported
                        save_deck(st.session_state.deck)
                        st.success(f"Replaced with {len(imported['cards'])} cards.")
                        st.rerun()
                with col2:
                    if st.button("Merge (add new)", width="stretch"):
                        existing_ids = {c["id"] for c in st.session_state.deck["cards"]}
                        added = 0
                        for card in imported.get("cards", []):
                            if card["id"] not in existing_ids:
                                st.session_state.deck["cards"].append(card)
                                added += 1
                        save_deck(st.session_state.deck)
                        st.success(f"Added {added} new cards.")
                        st.rerun()
            elif imported:
                st.error("Invalid file: No 'cards' key found.")

        st.divider()

        # Load sample data
        if len(st.session_state.deck["cards"]) == 0:
            if st.button("📚 Load Sample Medical Terms", width="stretch"):
                try:
                    with open("seed_data.json", "r", encoding="utf-8") as f:
                        seed = json.load(f)
                    st.session_state.deck = seed
                    save_deck(st.session_state.deck)
                    st.success("Loaded 11 sample medical aesthetic terms.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not load seed data: {e}")

        if st.button("🔄 Force reload from disk", width="stretch"):
            refresh_deck()
            st.rerun()

        st.caption("Data is automatically saved after every action.")

    # Main navigation via beautiful tabs (excellent on mobile)
    tab_review, tab_add, tab_browse, tab_stats = st.tabs(
        ["🧠 Review", "➕ Add Card", "📋 Browse & Search", "📊 Stats"]
    )

    with tab_review:
        render_review_tab(st.session_state.deck)

    with tab_add:
        render_add_tab(st.session_state.deck)

    with tab_browse:
        render_browse_tab(st.session_state.deck)

    with tab_stats:
        render_stats_tab(st.session_state.deck)

    # Footer
    st.divider()
    st.caption(
        "Preserves full compatibility with the original CLI • "
        "Use **Data Management** in the sidebar to export/import your cards"
    )


if __name__ == "__main__":
    main()

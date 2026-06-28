from pickle import FRAME
import turtle
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageSequence
import json
import os
import threading
import time
import math
import webbrowser
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ─── Screen ───────────────────────────────────────────────────────────────────
screen = turtle.Screen()
screen.setup(width=1376, height=768)
screen.title("🌍 MBOA — Cameroon Cultural Explorer")
screen.tracer(0)

# ─── Globals ──────────────────────────────────────────────────────────────────
get_username  = ""
get_password  = ""
user_status   = False
_active_chart = None
_active_widgets: list = []   # tkinter widgets to clean up on screen change
_logo_angle   = 0.0          # rotating logo star angle

# ─── Cameroon flag palette ────────────────────────────────────────────────────
C_GREEN  = "#007a3d"
C_RED    = "#ce1126"
C_YELLOW = "#fcd116"
C_DARK   = "#040d1f"
C_PANEL  = "#071330"

# ─── JSON helpers ─────────────────────────────────────────────────────────────
def _save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def _load(path, default):
    if not os.path.exists(path):
        _save(path, default); return dict(default)
    try:
        with open(path) as f: data = json.load(f)
        return data if data else (_save(path, default) or dict(default))
    except (json.JSONDecodeError, ValueError):
        _save(path, default); return dict(default)

# ─── Widget clean-up ──────────────────────────────────────────────────────────
def _destroy_all():
    global _active_chart, _active_widgets
    for w in _active_widgets:
        try: w.destroy()
        except Exception: pass
    _active_widgets.clear()
    if _active_chart:
        try:
            _active_chart.get_tk_widget().destroy()
            plt.close("all")
        except Exception: pass
        _active_chart = None

def _track(widget):
    _active_widgets.append(widget)
    return widget

# ─── Root window helper ───────────────────────────────────────────────────────
def _root():
    return screen.getcanvas().winfo_toplevel()

# ═════════════════════════════════════════════════════════════════════════════
#  MBOA ANIMATED LOGO
# ═════════════════════════════════════════════════════════════════════════════
#  MENU POPUP  (replaces textinput for nav bar items)
# ═════════════════════════════════════════════════════════════════════════════
_MENU_CONTENT = {
    "Home": (
        "🏠  Welcome to MBOA",
        "MBOA is Cameroon's premier digital cultural explorer.\n\n"
        "Discover the richness of Cameroon's 10 regions — from the Toghu "
        "royal cloth of the North West to the Makossa beats of the Littoral "
        "coast. Sign up or log in to unlock all interactive content."
    ),
    "About Us": (
        "ℹ️  About MBOA",
        "MBOA — meaning 'Homeland' in Cameroonian Pidgin — is a cultural "
        "heritage platform celebrating Africa's most diverse nation.\n\n"
        "Our mission: preserve and share the traditions, cuisine, music, art, "
        "and festivals of Cameroon's 280+ ethnic groups with the world."
    ),
    "Culture": (
        "🎭  Explore Culture",
        "Cameroon is called 'Africa in Miniature' for good reason — it packs "
        "the diversity of an entire continent into one country.\n\n"
        "Regions to explore:\n"
        "  🟢 North West — Toghu, Njangi, Fon ceremonies\n"
        "  🔴 Center — Ngondo Sawa water festival\n"
        "  🟡 Littoral — Makossa, Ndolé, Assiko beats\n"
        "  🟢 Far North — Kilishi, Maroua crafts, Sultanate\n\n"
        "Sign up to unlock all regions!"
    ),
    "Movies": (
        "🎬  Cameroonian Cinema",
        "Cameroonian cinema is on the rise!\n\n"
        "🏆 The Fisherman's Diary (2020) — Cameroon's first Oscar submission\n"
        "🎞️  Muna Moto (1975) — Won at Cannes Critics' Week\n"
        "🎬  Nganu — Exploring identity and tradition\n\n"
        "Sign up to explore the full Cameroonian Movies section!"
    ),
    "Dishes": (
        "🍲  Traditional Dishes",
        "Cameroonian cuisine is as diverse as its people:\n\n"
        "🥘 Achu Soup — NW pounded cocoyam + palm-oil broth\n"
        "🌿 Ndolé — The national dish (bitter leaf + groundnuts)\n"
        "🍖 Kilishi — Spiced air-dried beef from the Far North\n"
        "🐟 Mbanga Soup — Palm-nut coastal stew\n"
        "🌽 Fufu & Njama-Njama — NW daily staple\n\n"
        "Sign up to explore the full Dishes section!"
    ),
}

def _show_menu_popup(parent, menu_key):
    """Show a styled info popup for a nav menu item."""
    title, content = _MENU_CONTENT[menu_key]
    popup = tk.Toplevel(parent)
    popup.title(title)
    popup.geometry("540x340")
    popup.resizable(False, False)
    popup.configure(bg=C_PANEL)
    popup.after(100, popup.grab_set)
    # Centre over parent
    popup.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width()  - 540) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - 340) // 2
    popup.geometry(f"540x340+{px}+{py}")

    # Title bar
    tk.Label(popup, text=title, bg=C_RED, fg=C_YELLOW,
             font=("Arial", 14, "bold"), pady=8).pack(fill="x")

    # Flag stripe
    stripe = tk.Frame(popup, height=5); stripe.pack(fill="x")
    for col in [C_GREEN, C_RED, C_YELLOW, C_GREEN, C_RED, C_YELLOW]:
        tk.Frame(stripe, bg=col, width=90, height=5).pack(side="left")

    # Content
    tk.Label(popup, text=content, bg=C_PANEL, fg="white",
             font=("Arial", 11), wraplength=500, justify="left",
             padx=18, pady=14, anchor="nw").pack(fill="both", expand=True)

    # Close + Sign Up buttons
    btn = tk.Frame(popup, bg=C_PANEL); btn.pack(fill="x", padx=16, pady=8)
    tk.Button(btn, text="Close", command=popup.destroy,
              bg=C_DARK, fg="white", font=("Arial", 11, "bold"),
              relief="flat", cursor="hand2", padx=20).pack(side="right", padx=4)
    if menu_key in ("Movies", "Dishes", "Culture"):
        tk.Button(btn, text="Sign Up to Explore →",
                  command=lambda: (popup.destroy(), display_signup()),
                  bg=C_GREEN, fg="white", font=("Arial", 11, "bold"),
                  relief="flat", cursor="hand2", padx=16).pack(side="left", padx=4)

# ═════════════════════════════════════════════════════════════════════════════
#  SEARCH BAR  (placed top-right of home screens)
# ═════════════════════════════════════════════════════════════════════════════
_SEARCH_INDEX = {}  # built lazily

def _build_search_index():
    global _SEARCH_INDEX
    _SEARCH_INDEX = {}
    for key, (bg, title, text) in INFO.items():
        for word in (title + " " + text).lower().split():
            _SEARCH_INDEX.setdefault(word, []).append(key)
    for rkey, cfg in REGIONS.items():
        for word in (cfg["label"] + " " + cfg["fact"]).lower().split():
            _SEARCH_INDEX.setdefault(word, key).append(rkey) \
                if isinstance(_SEARCH_INDEX.get(word), list) else None

def _create_search_bar(root, authenticated=False):
    """Search bar widget at top-right corner of the home screen."""
    frm = tk.Frame(root, bg=C_DARK, relief="flat")
    frm.place(x=1020, y=6, width=350, height=34)
    _track(frm)

    entry = tk.Entry(frm, font=("Arial", 12), bg="#0d1f42", fg="white",
                     insertbackground=C_YELLOW, relief="flat",
                     highlightbackground=C_YELLOW, highlightthickness=1)
    entry.insert(0, "🔍  Search culture, dishes, music…")
    entry.config(fg="#888888")
    entry.place(x=0, y=0, width=280, height=34)

    def _clear_hint(e):
        if entry.get().startswith("🔍"):
            entry.delete(0, "end"); entry.config(fg="white")
    def _restore_hint(e):
        if not entry.get().strip():
            entry.insert(0, "🔍  Search culture, dishes, music…"); entry.config(fg="#888888")

    entry.bind("<FocusIn>",  _clear_hint)
    entry.bind("<FocusOut>", _restore_hint)

    def _do_search(e=None):
        query = entry.get().strip().lower()
        if not query or query.startswith("🔍"):
            return
        # Direct match in INFO titles
        for key, (bg, title, text) in INFO.items():
            if query in title.lower() or query in key.lower():
                if authenticated:
                    open_info_screen(key, displaying_Home)
                else:
                    _show_menu_popup(root, "Home")
                return
        # Match region names
        for rkey, cfg in REGIONS.items():
            if query in cfg["label"].lower() or query in rkey.lower():
                if authenticated:
                    open_region_screen(rkey)
                else:
                    _show_menu_popup(root, "Culture")
                return
        # No match — show hint
        _hint = tk.Label(root, text=f'No results for "{query}" — try: achu, music, ngondo, littoral…',
                         bg=C_RED, fg="white", font=("Arial", 10))
        _hint.place(x=1020, y=42, width=350, height=24)
        _track(_hint)
        root.after(2500, lambda: _hint.destroy() if _hint.winfo_exists() else None)

    entry.bind("<Return>", _do_search)
    tk.Button(frm, text="Go", command=_do_search,
              bg=C_GREEN, fg="white", font=("Arial", 11, "bold"),
              relief="flat", cursor="hand2").place(x=282, y=0, width=68, height=34)

# ═════════════════════════════════════════════════════════════════════════════
#  TICKER BAR
# ═════════════════════════════════════════════════════════════════════════════
_TICKER_TEXT = (
    "🌿 Welcome to MBOA — Cameroon Cultural Explorer  ★  "
    "Discover the 10 Regions of Cameroon  ✦  "
    "NW Toghu · Ngondo Sawa · Littoral Ndolé · Far North Kilishi  ★  "
    "Mount Cameroon Race of Hope  ✦  Makossa · Assiko · Nggemba  ★  "
    "Cameroon: Africa in Miniature  ✦  Click any card to explore!  ★  "
)

def _create_ticker(root):
    frm = tk.Frame(root, bg=C_DARK, height=26)
    frm.place(x=0, y=742, width=1376, height=26)
    _track(frm)

    lbl = tk.Label(frm, text="", bg=C_DARK, fg=C_YELLOW,
                   font=("Arial", 10, "bold"))
    lbl.place(x=0, y=0, width=1376, height=26)
    _track(lbl)

    double = _TICKER_TEXT * 2
    idx    = [0]

    def scroll():
        try:
            idx[0] = (idx[0] + 1) % len(_TICKER_TEXT)
            lbl.config(text=double[idx[0]: idx[0] + 130])
            root.after(38, scroll)
        except tk.TclError:
            pass

    root.after(200, scroll)

# ═════════════════════════════════════════════════════════════════════════════
#  MBOA FLIX LOGO ANIMATION  (top-left overlay on home screens)
# ═════════════════════════════════════════════════════════════════════════════
def _animate_mboa_logo(root):
    """Pulsing colour-cycling MBOA FLIX logo at top-left corner."""
    cnv = tk.Canvas(root, width=210, height=46, bg=C_DARK,
                    highlightthickness=0, bd=0)
    cnv.place(x=6, y=4)
    _track(cnv)

    # Static star accent
    cnv.create_text(18, 23, text="★", fill=C_YELLOW,
                    font=("Arial", 14, "bold"))
    # Main logo text
    txt = cnv.create_text(110, 16, text="MBOA FLIX",
                          fill=C_YELLOW, font=("Arial", 15, "bold"))
    sub = cnv.create_text(110, 34, text="Cameroon Cultural Explorer",
                          fill="white", font=("Arial", 8, "italic"))
    # Colour cycle for glow effect
    _palette = [C_YELLOW, C_GREEN, C_YELLOW, C_RED, C_YELLOW]
    _idx = [0]

    def _glow():
        try:
            _idx[0] = (_idx[0] + 1) % len(_palette)
            cnv.itemconfig(txt, fill=_palette[_idx[0]])
            cnv.itemconfig(sub, fill="#cccccc" if _idx[0] % 2 == 0 else C_YELLOW)
            root.after(600, _glow)
        except tk.TclError:
            pass

    root.after(0, _glow)

# ═════════════════════════════════════════════════════════════════════════════
#  HEADER BANNER (region screens)
# ═════════════════════════════════════════════════════════════════════════════
def _create_header(root, title, subtitle=""):
    frm = tk.Frame(root, bg=C_DARK, relief="flat")
    frm.place(x=0, y=0, width=1376, height=34)
    _track(frm)

    tk.Label(frm, text=f"  🌍  {title}", bg=C_DARK, fg=C_YELLOW,
             font=("Arial", 13, "bold"), anchor="w").place(x=0, y=0, width=820, height=34)
    if subtitle:
        tk.Label(frm, text=subtitle, bg=C_DARK, fg="white",
                 font=("Arial", 10), anchor="e").place(x=820, y=0, width=556, height=34)

# ═════════════════════════════════════════════════════════════════════════════
#  INFO CONTENT
# ═════════════════════════════════════════════════════════════════════════════
INFO = {
    "craftship": ("CraftManship.gif", "North West Craftmanship",
        "The NW Region is renowned for exceptional craftmanship. Artisans create beautiful Toghu "
        "cloth, intricately woven baskets, and carved wooden sculptures. The Bamileke and Bamenda "
        "people are master craftsmen whose work is sought across Africa. Traditional blacksmithing, "
        "pottery, and bead-making are key crafts. Royal palace craftsmen produce regalia for the Fon. "
        "The handicraft markets of Bamenda reveal a vibrant creative tradition passed through generations."),
    "weaving": ("Toghu2.gif", "NW Weaving Patterns",
        "Weaving is central to North West culture. The famous Toghu fabric features bold geometric "
        "patterns on black velvet, worn at royal ceremonies and festivals. Weavers use traditional "
        "looms and each pattern carries symbolic meaning relating to clan history or royal status. "
        "Raffia weaving produces hats, bags, and decorative items sold at markets. Women master "
        "the art of strip weaving, creating colourful wrappers worn at cultural dances."),
    "nw_dishes": ("Toghu2.gif", "NW Traditional Dishes",
        "The NW Region boasts rich traditional cuisine. Achu soup — pounded cocoyam with yellow "
        "palm-oil soup containing smoked fish and crayfish — is served at weddings and royal events. "
        "Fufu corn with njama-njama (huckleberry leaves) is a daily staple. Koki beans (steamed "
        "cowpeas wrapped in leaves), grilled plantains, and pepper soup with bushmeat complete the "
        "culinary landscape. Food is central to every festival and community celebration."),
    "music": ("Toghu2.gif", "NW Traditional Music",
        "Music in the NW Region reflects its diverse ethnic groups. The Bamileke people are known "
        "for energetic nggemba dances. Traditional instruments include the balafon (xylophone), "
        "ngoni, wooden flute, and talking drum. Cultural dances like Tso, Achebe, and Aghem "
        "involve elaborate costumes and rhythmic drumming. Music accompanies every major life "
        "event — birth, marriage, harvest, and royal ceremonies of the Fon (king)."),
    "njangi": ("Toghu2.gif", "Njangi — Community Savings",
        "Njangi is a traditional rotating savings and credit group unique to Cameroon. Members pool "
        "money and take turns receiving the full sum, building financial solidarity and community "
        "trust. Njangi groups celebrate with music, food, and dance when a member benefits. This "
        "practice has evolved into urban credit unions helping members start businesses, pay school "
        "fees, or build homes — a powerful economic tool rooted in communal values."),
    "traditional_meal": ("Ngondo.gif", "Ngondo — Traditional Meals",
        "The Ngondo festival celebrates the Sawa people of Douala and the Mungo River basin. "
        "Traditional meals feature fish-based dishes since the Sawa are river dwellers. Mbanga "
        "soup with crayfish, ndolé (bitter-leaf stew), and grilled fish are central to "
        "celebrations. River shrimp and crabs are delicacies prepared during the sacred water "
        "ceremony at the Wouri River, where food offerings are made to ancestral spirits."),
    "traditional_dress": ("Ngondo.gif", "Ngondo — Traditional Dress",
        "During Ngondo, the Sawa people wear magnificent traditional attire. Women don embroidered "
        "raffia wraps and headpieces decorated with cowrie shells and beads. Men wear ceremonial "
        "robes and carry carved staffs symbolising authority and spiritual connection. The Mboa Mato "
        "outfit of the Bassa features bold earth tones. Chiefs and dignitaries wear elaborate coral "
        "bead regalia during river processions on the sacred Wouri."),
    "ngondo_dishes": ("Ngondo.gif", "Ngondo Festival Dishes",
        "Ngondo brings together diverse Sawa coastal dishes. Ekwang (cocoyam in leaves), sanga "
        "(corn pudding), and ndolé are festival favourites. Kpem (plantain porridge with palm-nut "
        "sauce) is served at communal feasts. Fish from the Wouri River is smoked, stewed, or "
        "grilled. Grilled prawns and palm-wine accompany the riverside celebrations that honour "
        "Jengu, the sacred water spirit of the Sawa people."),
    "ngondo_music": ("Ngondo.gif", "Ngondo Festival Music",
        "Music is the heartbeat of Ngondo. Makossa originated from the Sawa people and became "
        "Cameroon's national urban sound. During Ngondo, percussion instruments, xylophones, "
        "and ceremonial horns fill the riverside. Women perform the Asala dance while men "
        "paddle decorated canoes in the sacred river race. Spiritual chants and songs are "
        "offered to Jengu, the mermaid spirit, in ancient rites passed down for centuries."),
    "ndole": ("Littoral.gif", "Littoral — Ndolé",
        "Ndolé is Cameroon's national dish, from the Bassa people of the Littoral region. Made "
        "from bitter leaf, groundnuts, crayfish, and smoked fish or meat, it is a rich, "
        "flavourful stew. Ndolé is eaten with boiled plantains, miondo (cassava sticks), or "
        "rice. Found on menus from Douala to Yaoundé and in the diaspora worldwide, it is the "
        "most internationally recognised symbol of Cameroonian cuisine."),
    "sawa_attire": ("Littoral.gif", "Littoral — Sawa Attire",
        "The Sawa people of the Littoral region have distinctive ceremonial clothing. Women wear "
        "colourful wrappers with embroidered blouses and elaborate headwraps for festivals. Men "
        "don the traditional gandoura robe or embroidered tunics. Coral beads and cowrie shell "
        "jewellery complete the look. Each Sawa subgroup — Bassa, Bakoko — has unique colour "
        "codes and beadwork patterns that communicate status and heritage."),
    "coastal_craft": ("Littoral.gif", "Littoral — Coastal Craftwork",
        "The Littoral coastline inspires rich craft traditions. Fishermen create knotted nets "
        "and carved wooden canoes using ancestral techniques. Basket weaving using raffia and "
        "rattan produces items sold across Cameroon and exported to Europe. Sculptors carve "
        "wooden masks depicting Jengu (water spirit) for ceremonial use. Pottery workshops in "
        "Edea produce functional and decorative ceramics blending utility with spiritual meaning."),
    "assiko": ("Littoral.gif", "Littoral — Assiko Beats",
        "Assiko is a guitar-based music style from the Bassa people of the Littoral region. "
        "Characterised by fast fingerpicking on acoustic guitar paired with wooden percussion, "
        "it is lively and infectious. Assiko evolved from traditional music and influenced the "
        "development of Makossa. Anne-Marie Nzié made Assiko internationally celebrated. "
        "The dance features quick hip movements and joyful communal energy at celebrations."),
    "dress_code": ("Farnorth.gif", "Far North — Traditional Dress",
        "The Far North — home to Fulani, Kanuri, Mandara, and Kotoko peoples — has stunning "
        "traditional dress. Men wear flowing grand boubous with embroidered necklines, leather "
        "sandals, and embroidered caps. Women wear colourful wraps with matching headties and "
        "silver jewellery. During Ramadan and the Sultan's court ceremonies in Maroua, the "
        "most elaborate attires are displayed in magnificent royal processions."),
    "fn_dishes": ("Farnorth.gif", "Far North — Traditional Dishes",
        "Far North cuisine reflects Sahelian and Islamic influences. Kilishi — spiced, "
        "air-dried beef jerky marinated in groundnut paste and spices — is the region's most "
        "famous export, sold across Cameroon. Gbodo (fermented locust beans) enriches sauces. "
        "Tuwo (thick millet or sorghum pudding) served with leaf soups is a staple meal. "
        "Brochettes (meat skewers) and fried fish from Lake Chad complete the flavour palette."),
    "fn_craft": ("Farnorth.gif", "Far North — Craftwork",
        "The Far North is famous for exceptional craftsmanship. Fulani bronze casting produces "
        "stunning jewellery, figurines, and decorative items sold across West Africa. Leather "
        "tanning in Maroua creates beautifully crafted bags, belts, shoes, and horse saddles "
        "prized internationally. Pottery in the Mandara Mountains uses techniques unchanged for "
        "centuries. Maroua's Grand Marché is a treasure trove of artisan masterpieces."),
    "mining": ("Farnorth.gif", "Far North — Royal Heritage",
        "The Far North Region holds deep cultural heritage. The Sultanate of Maroua maintains "
        "centuries-old royal traditions with magnificent palaces and court ceremonies. The "
        "Lamidat system governs communities through Lamidos (traditional chiefs) with elaborate "
        "rituals. Waza National Park hosts elephants, lions, and giraffes. The Mandara Mountains "
        "shelter ancient stone-house villages — a UNESCO World Heritage candidate site."),
    "mount_cameroon": ("Trendings.gif", "Mount Cameroon Race of Hope",
        "The Mount Cameroon Race of Hope is one of Africa's most prestigious mountain races, "
        "held annually on the slopes of Mount Cameroon (4,095m / 13,435ft). Runners ascend "
        "and descend the active volcano in a gruelling endurance event. The race began in 1973 "
        "and attracts elite athletes from across the globe. Local Bakweri runners dominate due "
        "to their high-altitude training. It celebrates Cameroon's sporting culture and the "
        "mountain's deep spiritual significance to the Bakweri people."),
    "viral_vibe": ("Trendings.gif", "Viral Cameroon Vibe",
        "Cameroonian culture is conquering social media. Afrobeats artists Magasco, Mr Leo, "
        "Blanche Bailly, and Stanley Enow have millions of global streams. The Camer swagger "
        "fashion — bold prints, designer sunglasses, vibrant colours — trends on Instagram and "
        "TikTok. Camfranglais (French + English + Cameroonian Pidgin) is becoming a global "
        "cultural export. Street food videos, Mboko comedy skits, and amapiano dance challenges "
        "regularly go viral, putting Cameroon firmly on the world's cultural map."),
    "nganu": ("Cameroonian_movies.gif", "Nganu — Cameroonian Cinema",
        "Nganu is a celebrated Cameroonian film exploring themes of identity, tradition, and "
        "modernity. Cameroonian cinema has grown steadily with powerful storytelling rooted in "
        "local culture. Muna Moto (1975) by Jean-Pierre Dikongué-Pipa won at the Cannes "
        "Critics' Week. Yaoundé's vibrant film scene produces drama, comedy, and documentary "
        "works. Cameroonian filmmakers are gaining recognition at FESPACO and the global "
        "diaspora festival circuit, representing the new African cinema wave."),
    "fishermans": ("Cameroonian_movies.gif", "The Fisherman's Diary",
        "The Fisherman's Diary (2020), directed by Enah Johnscott, was Cameroon's first film "
        "submitted for Academy Award (Oscar) consideration. It tells the moving story of a "
        "young girl fighting for her right to education in a tight-knit fishing community on "
        "Cameroon's coast. Shot entirely on location with local actors, it won multiple "
        "international festival awards and represents a powerful new wave of authentic, "
        "locally produced Cameroonian cinema gaining worldwide recognition."),
    "achu": ("Cmeroonian_Dishes.gif", "Achu Soup — NW Delicacy",
        "Achu soup is the flagship dish of the North West Region and one of Cameroon's most "
        "celebrated traditional meals. Pounded cocoyam (taro) is shaped into a smooth dome "
        "and served with spiced yellow palm-oil soup containing smoked fish, crayfish, "
        "limestone (kanwa/trona), and aromatic spices. Achu is eaten at weddings, funerals, "
        "and royal ceremonies. Families gather around one communal bowl — sharing is the ritual. "
        "Its rich flavour and smooth texture make it irreplaceable at every NW celebration."),
    "mbanga": ("Cmeroonian_Dishes.gif", "Mbanga Soup — Coastal Classic",
        "Mbanga soup is made from palm-nut extract simmered with fish, crayfish, and leafy "
        "greens — a staple along Cameroon's coast. The Sawa and Littoral peoples prepare it "
        "for celebrations and every family gathering. Its rich, orange-red oily broth is eaten "
        "with boiled plantains, yams, or water fufu. Each coastal community adds its own "
        "twist: river shrimp, smoked bushmeat, or perch from the Mungo River. It represents "
        "the abundance of Cameroon's coastal waters and fertile agricultural lands."),
}

# ═════════════════════════════════════════════════════════════════════════════
#  REGION CONFIG
# ═════════════════════════════════════════════════════════════════════════════
REGIONS = {
    "NW": {
        "bg": "Toghu2.gif",
        "json": "Toghu_NW.json",
        "chart_title": "Toghu NW",
        "default": {"Craftmanship": 0, "Weaving": 0, "Dishes": 0, "Music": 0, "Njangi": 0},
        "colors": [C_YELLOW, "#758bfd", "#e8998d", C_RED, C_GREEN],
        "info_keys": ["craftship", "weaving", "nw_dishes", "music", "njangi"],
        "icons": ["icon1.gif","icon2.gif","icon3.gif","icon4.gif","icon5.gif"],
        "zones": [(-635,-395,-250,67),(-376,-136,-249,63),(-119,118,-249,65),(138,377,-243,65),(391,631,-246,64)],
        "label": "North West — Toghu Culture",
        "fact": "Home of the Fon (King) and the famous Toghu royal cloth.",
    },
    "Ngondo": {
        "bg": "Ngondo.gif",
        "json": "Ngondo_CN.json",
        "chart_title": "Ngondo",
        "default": {"Trad_Meal": 0, "Trad_Dress": 0, "Festival_Dishes": 0, "Music": 0},
        "colors": [C_YELLOW, "#758bfd", "#e8998d", C_GREEN],
        "info_keys": ["traditional_meal","traditional_dress","ngondo_dishes","ngondo_music"],
        "icons": ["icon7.gif","icon8.gif","icon9.gif","icon10.gif"],
        "zones": [(-635,-355,-250,67),(-330,-50,-249,63),(-24,256,-249,65),(282,562,-243,65)],
        "label": "Center — Ngondo Sawa Festival",
        "fact": "The Ngondo water festival honours the Jengu spirit of the Wouri River.",
    },
    "Littoral": {
        "bg": "Littoral.gif",
        "json": "Littoral.json",
        "chart_title": "Littoral",
        "default": {"Ndole": 0, "Sawa_Attire": 0, "Coastal_Craft": 0, "Assiko": 0},
        "colors": [C_YELLOW, "#758bfd", "#e8998d", C_RED],
        "info_keys": ["ndole","sawa_attire","coastal_craft","assiko"],
        "icons": ["icon12.gif","icon13.gif","icon14.gif","icon15.gif"],
        "zones": [(-635,-355,-250,67),(-330,-50,-249,63),(-24,256,-249,65),(282,562,-243,65)],
        "label": "Littoral — Sawa Coast Culture",
        "fact": "Origin of Makossa and Ndolé — Cameroon's national dish.",
    },
    "FarNorth": {
        "bg": "Farnorth.gif",
        "json": "Farnorth.json",
        "chart_title": "Far North",
        "default": {"Dress_Code": 0, "Dishes": 0, "Craftwork": 0, "Heritage": 0},
        "colors": [C_YELLOW, "#758bfd", C_RED, C_GREEN],
        "info_keys": ["dress_code","fn_dishes","fn_craft","mining"],
        "icons": ["icon16.gif","icon17.gif","icon18.gif","icon19.gif"],
        "zones": [(-635,-355,-250,67),(-330,-50,-249,63),(-24,256,-249,65),(282,562,-243,65)],
        "label": "Far North — Sahelian Heritage",
        "fact": "Home of the Sultanate of Maroua and world-famous Kilishi.",
    },
    "Trendings": {
        "bg": "Trendings.gif",
        "json": "Trendings.json",
        "chart_title": "Trending",
        "default": {"Mount_Cameroon_Race": 0, "Viral_Vibe": 0},
        "colors": [C_RED, C_YELLOW],
        "info_keys": ["mount_cameroon","viral_vibe"],
        "icons": ["icon22.gif","icon23.gif"],
        "zones": [(-400,-120,-250,67),(140,420,-249,63)],
        "label": "Trending in Cameroon 🔥",
        "fact": "Cameroon: Africa in Miniature — 280+ languages, 10 regions.",
    },
    "Movies": {
        "bg": "Cameroonian_movies.gif",
        "json": "cameroonian_movies.json",
        "chart_title": "Movies",
        "default": {"Nganu": 0, "The_Fishermans": 0},
        "colors": [C_GREEN, C_YELLOW],
        "info_keys": ["nganu","fishermans"],
        "icons": ["icon23.gif","icon24.gif"],
        "zones": [(-400,-120,-250,67),(140,420,-249,63)],
        "label": "Cameroonian Cinema 🎬",
        "fact": "The Fisherman's Diary was Cameroon's first Oscar submission.",
    },
    "Dishes": {
        "bg": "Cmeroonian_Dishes.gif",
        "json": "Cameroonian_Dishes.json",
        "chart_title": "Dishes",
        "default": {"Achu_Soup": 0, "Mbanga_Soup": 0},
        "colors": [C_YELLOW, C_RED],
        "info_keys": ["achu","mbanga"],
        "icons": ["icon22.gif","icon7.gif"],
        "zones": [(-400,-120,-250,67),(140,420,-249,63)],
        "label": "Cameroonian Dishes 🍲",
        "fact": "Achu soup and Ndolé are the pride of Cameroonian cuisine.",
    },
}

HOME_ZONES = [
    (-638,-332,-61,100,"NW"), (-315,-10,-61,98,"Ngondo"),
    (7,312,-67,98,"Littoral"), (332,636,-61,96,"FarNorth"),
    (-640,-214,-302,-174,"Trendings"), (-168,210,-304,-179,"Movies"),
    (248,606,-311,-173,"Dishes"),
]

# ═════════════════════════════════════════════════════════════════════════════
#  INFO SCREEN  — dark overlay panel with animated typing
# ═════════════════════════════════════════════════════════════════════════════
def open_info_screen(info_key, back_fn):
    _destroy_all()
    bg, title, text = INFO[info_key]
    screen.clear()
    screen.bgpic(bg)
    screen.title(f"📖 {title}")
    root = _root()

    # ── Dark overlay panel (left, avoids right image content) ──
    panel = tk.Frame(root, bg=C_PANEL, relief="ridge", bd=2,
                     highlightbackground=C_YELLOW, highlightthickness=2)
    panel.place(x=25, y=70, width=1340, height=670)
    _track(panel)

    # Title bar
    tk.Label(panel, text=title, bg=C_RED, fg=C_YELLOW,
             font=("Arial", 14, "bold"), wraplength=630, justify="center",
             pady=6).pack(fill="x")

    # Cameroon flag stripe
    stripe = tk.Frame(panel, height=4)
    stripe.pack(fill="x")
    for col in [C_GREEN, C_RED, C_YELLOW, C_GREEN, C_RED, C_YELLOW]:
        tk.Frame(stripe, bg=col, width=110, height=4).pack(side="left")

    # Text area
    txt = tk.Text(panel, bg=C_DARK, fg="white", font=("Arial", 12),
                  wrap="word", relief="flat", padx=12, pady=8,
                  selectbackground=C_RED, insertbackground=C_YELLOW,
                  state="normal", cursor="arrow")
    txt.pack(fill="both", expand=True, padx=4, pady=4)
    _track(txt)

    # Stats row
    stats_key = list(INFO).index(info_key)
    stats_frm = tk.Frame(panel, bg=C_PANEL)
    stats_frm.pack(fill="x")
    tk.Label(stats_frm, text="🌍 Cameroon Cultural Explorer", bg=C_PANEL,
             fg=C_YELLOW, font=("Arial", 9)).pack(side="left", padx=8)
    tk.Label(stats_frm, text=f"Topic #{stats_key + 1} of {len(INFO)}",
             bg=C_PANEL, fg="white", font=("Arial", 9)).pack(side="right", padx=8)

    # Back button
    btn_frm = tk.Frame(panel, bg=C_PANEL)
    btn_frm.pack(fill="x", pady=4)
    tk.Button(btn_frm, text="◀  Go Back", command=lambda: _go_back(),
              bg=C_GREEN, fg="white", font=("Arial", 12, "bold"),
              activebackground="#005a2e", relief="flat", cursor="hand2",
              pady=4).pack(side="left", padx=10, fill="x", expand=True)
    tk.Button(btn_frm, text="🏠  Home", command=lambda: (_go_back_home()),
              bg=C_RED, fg="white", font=("Arial", 12, "bold"),
              activebackground="#8b000e", relief="flat", cursor="hand2",
              pady=4).pack(side="right", padx=10, fill="x", expand=True)
    _track(btn_frm)

    # Ticker
    _create_ticker(root)

    # Animate text character by character
    chars = list(text)
    idx   = [0]
    def _type():
        try:
            if idx[0] < len(chars):
                txt.config(state="normal")
                txt.insert("end", chars[idx[0]])
                txt.see("end")
                txt.config(state="disabled")
                idx[0] += 1
                root.after(14, _type)
        except tk.TclError:
            pass
    root.after(300, _type)

    def _go_back():
        screen.onclick(None)
        _destroy_all()
        back_fn()

    def _go_back_home():
        screen.onclick(None)
        _destroy_all()
        displaying_Home()

    screen.onclick(None)  # disable accidental clicks during read

# ═════════════════════════════════════════════════════════════════════════════
#  REGION SCREEN
# ═════════════════════════════════════════════════════════════════════════════
def open_region_screen(region_key):
    global _active_chart
    _destroy_all()

    cfg      = REGIONS[region_key]
    screen.clear()
    screen.bgpic(cfg["bg"])
    screen.title(f"🌍 {cfg['label']}")
    root = _root()

    # Register icon shapes
    for ico in cfg["icons"]:
        if os.path.exists(ico):
            try: screen.addshape(ico)
            except Exception: pass

    # ── Header ────────────────────────────────────────────────
    _create_header(root, cfg["label"], cfg["fact"])

    # ── Bar chart (small, top-right) ──────────────────────────
    data    = _load(cfg["json"], cfg["default"])
    options = list(data.keys())

    fig, ax = plt.subplots(figsize=(3.2, 1.9))
    fig.patch.set_facecolor(C_DARK)
    ax.set_facecolor("#0d1f42")

    chart = FigureCanvasTkAgg(fig, master=root)
    chart.get_tk_widget().place(x=46, y=30, width=1300, height=250)
    _active_chart = chart

    def _draw_chart():
        d = _load(cfg["json"], cfg["default"])
        ax.clear()
        ax.set_facecolor("#0d1f42")
        bars = ax.bar(options, d.values(), color=cfg["colors"][:len(options)], alpha=0.85,
                      edgecolor="white", linewidth=0.5)
        for bar, val in zip(bars, d.values()):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                        str(int(val)), ha="center", va="bottom", color="white",
                        fontsize=7, fontweight="bold")
        ax.set_title(cfg["chart_title"], fontsize=10, fontweight="bold", color=C_YELLOW, pad=3)
        ax.set_ylabel("Clicks", fontsize=7, color="#aaaaaa")
        ax.tick_params(axis="x", colors="white", labelsize=7, rotation=15)
        ax.tick_params(axis="y", colors="#aaaaaa", labelsize=6)
        for spine in ax.spines.values(): spine.set_edgecolor("#1a2f5a")
        fig.tight_layout(pad=0.4)
        chart.draw()

    _draw_chart()

    # ── Popularity label (below chart) ───────────────────────
    pop_lbl = tk.Label(root, text="📊 Popularity Tracker — Click a card to vote!",
                       bg=C_DARK, fg=C_YELLOW, font=("Arial", 9, "italic"))
    pop_lbl.place(x=888, y=195, width=478, height=20)
    _track(pop_lbl)

    # ── Mouse-following cursor ────────────────────────────────
    game_started = [False]
    cursor_pen = turtle.Turtle()
    cursor_pen.penup(); cursor_pen.speed(0); cursor_pen.hideturtle()
    if cfg["icons"] and os.path.exists(cfg["icons"][0]):
        try: cursor_pen.shape(cfg["icons"][0]); cursor_pen.showturtle()
        except Exception: pass

    canvas = screen.getcanvas()

    def _follow(event):
        if game_started[0]: return
        mx = event.x - screen.window_width() / 2
        my = screen.window_height() / 2 - event.y
        cursor_pen.goto(mx, my)
        for i, (x1,x2,y1,y2) in enumerate(cfg["zones"]):
            if x1<=mx<=x2 and y1<=my<=y2 and i < len(cfg["icons"]):
                try: cursor_pen.shape(cfg["icons"][i])
                except Exception: pass
                break

    canvas.bind("<Motion>", _follow)

    # ── Click handler ─────────────────────────────────────────
    def _on_click(x, y):
        for i, (x1,x2,y1,y2) in enumerate(cfg["zones"]):
            if x1<=x<=x2 and y1<=y<=y2 and i < len(cfg["info_keys"]):
                game_started[0] = True
                canvas.unbind("<Motion>")
                turtle.onscreenclick(None)
                # Increment counter
                d = _load(cfg["json"], cfg["default"])
                key = list(d.keys())[i]
                d[key] += 1; _save(cfg["json"], d)
                open_info_screen(cfg["info_keys"][i],
                                 lambda rk=region_key: open_region_screen(rk))
                return

    turtle.onscreenclick(_on_click)

    # ── Back button (bottom-right) ────────────────────────────
    back_frm = tk.Frame(root, bg=C_DARK)
    back_frm.place(x=600, y=695, width=130, height=34)
    _track(back_frm)
    tk.Button(back_frm, text="◀ Home", bg=C_RED, fg="white",
              font=("Arial", 10, "bold"), relief="flat",
              cursor="hand2", activebackground="#8b000e",
              command=lambda: (canvas.unbind("<Motion>"),
                               turtle.onscreenclick(None),
                               _destroy_all(),
                               displaying_Home())
              ).pack(fill="both", expand=True)

    # ── Ticker ────────────────────────────────────────────────
    _create_ticker(root)

    # ── Keyboard shortcut ─────────────────────────────────────
    def _key_home(e=None):
        canvas.unbind("<Motion>")
        turtle.onscreenclick(None)
        _destroy_all()
        displaying_Home()

    root.bind("<h>", _key_home)
    root.bind("<H>", _key_home)
    root.bind("<Escape>", _key_home)

# ═════════════════════════════════════════════════════════════════════════════
#  AUTHENTICATED HOME
# ═════════════════════════════════════════════════════════════════════════════
def displaying_Home():
    _destroy_all()
    screen.clear()
    screen.bgpic("home.gif")
    screen.title("🌍 MBOA — Cameroon Cultural Explorer")
    root = _root()

    # ── Animated MBOA FLIX logo (top-left) ────────────────────
    _animate_mboa_logo(root)

    # ── Ticker ─────────────────────────────────────────────────
    _create_ticker(root)

    def _click(x, y):
        root = _root()
        # ── Nav menu items (top of screen) ──
        if -261<=x<=-186 and 328<=y<=366:
            _show_menu_popup(root, "Home");    return
        if -172<=x<=-83  and 327<=y<=364:
            _show_menu_popup(root, "About Us"); return
        if  -67<=x<=5    and 326<=y<=362:
            _show_menu_popup(root, "Culture"); return
        if   19<=x<=101  and 330<=y<=366:
            _show_menu_popup(root, "Movies");  return
        if  112<=x<=198  and 329<=y<=368:
            _show_menu_popup(root, "Dishes");  return
        # ── Social media footer icons ──────────────────────────
        if  480<=x<=540 and -358<=y<=-320:
            webbrowser.open("https://www.facebook.com"); return
        if  555<=x<=630 and -358<=y<=-320:
            webbrowser.open("https://www.youtube.com"); return
        # ── Region cards ──
        turtle.onscreenclick(None)
        for x1,x2,y1,y2,region in HOME_ZONES:
            if x1<=x<=x2 and y1<=y<=y2:
                _destroy_all()
                open_region_screen(region)
                return

    turtle.onscreenclick(_click)
    turtle.listen()

# ═════════════════════════════════════════════════════════════════════════════
#  LOGIN SCREEN
# ═════════════════════════════════════════════════════════════════════════════
def login_screen():
    root = _root()
    scr3 = tk.Toplevel(root)
    scr3.title("Login — MBOA Cameroon Cultural Explorer")
    scr3.geometry("1376x768"); scr3.resizable(False, False)
    scr3.after(100, scr3.grab_set)

    bg_img = ImageTk.PhotoImage(Image.open("option1.jpeg").resize((1376,768)), master=scr3)
    bg_lbl = tk.Label(scr3, image=bg_img); bg_lbl.image = bg_img; bg_lbl.pack()

    # Dark overlay panel — wider, taller, centred
    panel = tk.Frame(scr3, bg=C_PANEL, relief="ridge", bd=3,
                     highlightbackground=C_YELLOW, highlightthickness=3)
    panel.place(x=338, y=160, width=600, height=430)

    # Title
    tk.Label(panel, text="🌍   MBOA — Sign In", bg=C_RED, fg=C_YELLOW,
             font=("Arial", 20, "bold"), pady=10).pack(fill="x")

    # Flag stripe
    stripe = tk.Frame(panel, height=5); stripe.pack(fill="x")
    for col in [C_GREEN, C_RED, C_YELLOW, C_GREEN, C_RED, C_YELLOW]:
        tk.Frame(stripe, bg=col, width=100, height=5).pack(side="left")

    # Username
    tk.Label(panel, text="Username", bg=C_PANEL, fg="#cccccc",
             font=("Arial", 13, "bold"), anchor="w").pack(fill="x", padx=30, pady=(22,3))
    user_box = tk.Entry(panel, font=("Arial", 15), bg="#0d1f42", fg="white",
                        insertbackground=C_YELLOW, relief="flat",
                        highlightbackground=C_YELLOW, highlightthickness=1)
    user_box.pack(fill="x", padx=30, ipady=8)

    # Password
    tk.Label(panel, text="Password", bg=C_PANEL, fg="#cccccc",
             font=("Arial", 13, "bold"), anchor="w").pack(fill="x", padx=30, pady=(16,3))
    pass_box = tk.Entry(panel, font=("Arial", 15), bg="#0d1f42", fg="white",
                        insertbackground=C_YELLOW, show="●", relief="flat",
                        highlightbackground=C_YELLOW, highlightthickness=1)
    pass_box.pack(fill="x", padx=30, ipady=8)

    msg_lbl = tk.Label(panel, text="", bg=C_PANEL, fg=C_YELLOW, font=("Arial", 11))
    msg_lbl.pack(pady=6)

    def _login():
        global user_status
        u = user_box.get().strip(); p = pass_box.get().strip()
        if not u or not p:
            msg_lbl.config(text="❌ Please enter username and password", fg="#ff6666"); return
        try:
            with open("users.json") as f: users = json.load(f)
            if u in users and users[u] == p:
                user_status = True
                scr3.destroy(); displaying_Home()
            else:
                msg_lbl.config(text="❌ Incorrect username or password", fg="#ff6666")
                user_box.delete(0,"end"); pass_box.delete(0,"end")
        except FileNotFoundError:
            msg_lbl.config(text="❌ No users found — please sign up first", fg="#ff6666")
        except json.JSONDecodeError:
            msg_lbl.config(text="❌ User database error", fg="#ff6666")

    btn_frm = tk.Frame(panel, bg=C_PANEL)
    btn_frm.pack(fill="x", padx=30, pady=8)
    tk.Button(btn_frm, text="  Login  ", command=_login,
              bg=C_GREEN, fg="white", font=("Arial", 14, "bold"),
              relief="flat", cursor="hand2", pady=8
              ).pack(side="left", fill="x", expand=True, padx=4)
    tk.Button(btn_frm, text="  Sign Up  ", command=lambda: (scr3.destroy(), display_signup()),
              bg=C_RED, fg="white", font=("Arial", 14, "bold"),
              relief="flat", cursor="hand2", pady=8
              ).pack(side="right", fill="x", expand=True, padx=4)

    # Animated login GIF behind the panel
    def _play_gif():
        gif = Image.open("user_login.gif")
        frames = [ImageTk.PhotoImage(f.copy().convert("RGBA").resize((1376,768)), master=scr3)
                  for f in ImageSequence.Iterator(gif)]
        idx = [0]
        def _step():
            idx[0] = (idx[0]+1) % len(frames)
            try: bg_lbl.config(image=frames[idx[0]]); scr3.after(30, _step)
            except tk.TclError: pass
        scr3.after(0, _step)

    threading.Thread(target=_play_gif, daemon=True).start()
    user_box.focus_set()
    scr3.bind("<Return>", lambda e: _login())

# ═════════════════════════════════════════════════════════════════════════════
#  SIGNUP SCREEN
# ═════════════════════════════════════════════════════════════════════════════
def display_signup():
    root = _root()
    scr2 = tk.Toplevel(root)
    scr2.title("Sign Up — MBOA Cameroon Cultural Explorer")
    scr2.geometry("1376x768"); scr2.resizable(False, False)
    scr2.after(100, scr2.grab_set)

    bg_img = ImageTk.PhotoImage(Image.open("signup.jpg").resize((1376,768)), master=scr2)
    bg_lbl = tk.Label(scr2, image=bg_img); bg_lbl.image = bg_img; bg_lbl.pack()

    panel = tk.Frame(scr2, bg=C_PANEL, relief="ridge", bd=3,
                     highlightbackground=C_YELLOW, highlightthickness=2)
    panel.place(x=435, y=290, width=500, height=300)

    tk.Label(panel, text="🌍  Create Account", bg=C_RED, fg=C_YELLOW,
             font=("Arial",16,"bold")).pack(fill="x", pady=4)

    tk.Label(panel, text="Choose a Username:", bg=C_PANEL, fg="white",
             font=("Arial",12)).pack(pady=(14,2))
    user_box = tk.Entry(panel, font=("Arial",13), bg="#0a1428", fg="white",
                        insertbackground="white", relief="flat")
    user_box.pack(fill="x", padx=20)

    tk.Label(panel, text="Choose a Password:", bg=C_PANEL, fg="white",
             font=("Arial",12)).pack(pady=(10,2))
    pass_box = tk.Entry(panel, font=("Arial",13), bg="#0a1428", fg="white",
                        insertbackground="white", show="●", relief="flat")
    pass_box.pack(fill="x", padx=20)

    msg_lbl = tk.Label(panel, text="", bg=C_PANEL, fg=C_YELLOW, font=("Arial",10))
    msg_lbl.pack(pady=4)

    def _signup():
        global get_username, get_password
        u = user_box.get().strip(); p = pass_box.get().strip()
        if not u or not p:
            msg_lbl.config(text="❌ Please enter both username and password", fg="#ff6666"); return
        users = {}
        if os.path.exists("users.json"):
            try:
                with open("users.json") as f: users = json.load(f)
            except (json.JSONDecodeError, ValueError): users = {}
        if u in users:
            msg_lbl.config(text="❌ Username already taken", fg="#ff6666"); return
        users[u] = p
        with open("users.json","w") as f: json.dump(users, f, indent=4)
        get_username = u; get_password = p
        messagebox.showinfo("Success!", f"Account created for '{u}'!\nPlease log in.", parent=scr2)
        scr2.destroy(); login_screen()

    btn_frm = tk.Frame(panel, bg=C_PANEL)
    btn_frm.pack(fill="x", padx=20, pady=6)
    tk.Button(btn_frm, text="Create Account", command=_signup,
              bg=C_GREEN, fg="white", font=("Arial",12,"bold"),
              relief="flat", cursor="hand2").pack(side="left", fill="x", expand=True, padx=3)
    tk.Button(btn_frm, text="Already have account? Login",
              command=lambda: (scr2.destroy(), login_screen()),
              bg=C_RED, fg="white", font=("Arial",10,"bold"),
              relief="flat", cursor="hand2").pack(side="right", padx=3)

    user_box.focus_set()
    scr2.bind("<Return>", lambda e: _signup())

# ═════════════════════════════════════════════════════════════════════════════
#  PUBLIC HOME  (pre-login)
# ═════════════════════════════════════════════════════════════════════════════
def display_home():
    screen.bgpic("home.gif")
    screen.title("🌍 MBOA — Cameroon Cultural Explorer")
    root = _root()

    # ── Animated MBOA FLIX logo (top-left) ────────────────────
    _animate_mboa_logo(root)

    # ── Ticker ─────────────────────────────────────────────────
    _create_ticker(root)

    def _click(x, y):
        root = _root()
        # ── Nav menu items (top of screen) ──
        if -261<=x<=-186 and 328<=y<=366:
            _show_menu_popup(root, "Home");    return
        if -172<=x<=-83  and 327<=y<=364:
            _show_menu_popup(root, "About Us"); return
        if  -67<=x<=5    and 326<=y<=362:
            _show_menu_popup(root, "Culture"); return
        if   19<=x<=101  and 330<=y<=366:
            _show_menu_popup(root, "Movies");  return
        if  112<=x<=198  and 329<=y<=368:
            _show_menu_popup(root, "Dishes");  return
        # ── Social media footer icons ──────────────────────────
        if  480<=x<=540 and -358<=y<=-320:
            webbrowser.open("https://www.facebook.com"); return
        if  555<=x<=630 and -358<=y<=-320:
            webbrowser.open("https://www.youtube.com"); return
        # ── Region cards → prompt sign-up ──
        if   -638<=x<=-332 and -61<=y<=100:   display_signup()
        elif -315<=x<=-10  and -61<=y<=98:    display_signup()
        elif    7<=x<=312  and -67<=y<=98:    display_signup()
        elif  332<=x<=636  and -61<=y<=96:    display_signup()
        elif -640<=x<=-214 and -302<=y<=-174: display_signup()
        elif -168<=x<=210  and -304<=y<=-179: display_signup()
        elif  248<=x<=606  and -311<=y<=-173: display_signup()
        elif -504<=x<=-405 and  157<=y<=191:  display_signup()

    turtle.onscreenclick(_click)
    turtle.listen()

# ─── Launch ────────────────────────────────────────────────────────────────
display_home()
screen.mainloop()

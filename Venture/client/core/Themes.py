from dataclasses import dataclass
from typing import Final

@dataclass(frozen=True)
class GradientColourLayer:
    hex1: str
    hex2: str

class ThemeItems:
    """Attribute Name : Display Name"""
    CORE: Final = {
        "core_main_bg": "Background",
        "core_section_bg": "Sections",
        "core_panel_bg": "List Panels",
        "core_header_bg": "Headers",
        "core_text": "Text",
        "core_buttontext": "Button Text",
        "core_hltext": "Highlight Text",
        "core_border": "Borders"
    }
    STATES: Final = {
        "state_neutral_bg" : "Neutral",
        "state_neutral_border" : "Neutral Border",
        "state_neutral_border_hover" : "Neutral Border (Hovered)",
        "state_pos_bg" : "Positive",
        "state_pos_border" : "Positive Border",
        "state_pos_border_hover" : "Positive Border (Hovered)",
        "state_neg_bg" : "Negative",
        "state_neg_border" : "Negative Border",
        "state_neg_border_hover" : "Negative Border (Hovered)"
    }
    SIDEBAR: Final = {
        "sidebar_bg" : "Background",
        "sidebar_text" : "Text",
        "sidebar_bg_btn" : "Button BGs",
        "sidebar_border" : "Button Borders",
        "sidebar_hover_text" : "Text (Hovered)",
        "sidebar_hover_bg" : "Button BGs (Hovered)",
        "sidebar_hover_border" : "Button Borders (Hovered)",
    }
    SCROLLBAR: Final = {
        "scroll_track" : "Track",
        "scroll_handle" : "Handle",
        "scroll_handle_hover" : "Handle (Hovered)",
        "scroll_border" : "Borders"
    }
    DATACARDS: Final = {
        "card_progress" : "Progressbar",
        "card_project_bg" : "Project Cards",
        "card_project_text" : "Project Text",
        "card_project_border" : "Project Card Borders",
        "card_project_border_hover" : "Project Card Borders (Hovered)",
        "card_task_bg" : "Task Cards",
        "card_task_text" : "Task Text",
        "card_task_border" : "Task Card Borders",
        "card_task_border_hover" : "Task Card Borders (Hovered)"
    }

@dataclass(frozen=True)
class Theme:
    name: str

    # Core surfaces & text
    core_main_bg: GradientColourLayer
    core_section_bg: GradientColourLayer
    core_panel_bg: str  # default theme & behaviours render a semi-transparent black box (10, 10, 10, 0.5).
    core_header_bg: GradientColourLayer

    core_text: str
    core_buttontext: str
    core_hltext: str
    core_border: str

    # Semantic states
    state_neutral_bg: GradientColourLayer
    state_neutral_border: str
    state_neutral_border_hover: str

    state_pos_bg: GradientColourLayer
    state_pos_border: str
    state_pos_border_hover: str

    state_neg_bg: GradientColourLayer
    state_neg_border: str
    state_neg_border_hover: str

    # Sidebar
    sidebar_bg: GradientColourLayer
    sidebar_text: str
    sidebar_bg_btn: str
    sidebar_border: str
    sidebar_hover_text: str
    sidebar_hover_bg: str
    sidebar_hover_border: str

    # Scrollbars
    scroll_track: str
    scroll_handle: str
    scroll_handle_hover: str
    scroll_border: str

    # Data cards & progress
    card_progress: GradientColourLayer
    card_project_bg: GradientColourLayer
    card_project_text: str
    card_project_border: str
    card_project_border_hover: str

    card_task_bg: GradientColourLayer
    card_task_text: str
    card_task_border: str
    card_task_border_hover: str

    # note: for entries with two pairs, if the user wants a flat colour, 
    # second pair's value just copies the first 


THEME_DEFAULT = Theme(
    name="Venture",

    # Core surfaces & text
    core_main_bg=GradientColourLayer("#3e3e3e", "#252525"),
    core_section_bg=GradientColourLayer("#181818", "#252525"),
    core_panel_bg="",
    core_header_bg=GradientColourLayer("#222433","#15102E"),

    core_text="#ffffff",
    core_buttontext="#ffffff",
    core_hltext="#23f3d7",
    core_border="#000000",

    # Semantic States
    state_neutral_bg=GradientColourLayer("#444444", "#353535"),
    state_neutral_border="#000000",
    state_neutral_border_hover="#ffffff",

    state_pos_bg=GradientColourLayer("#00a0bd", "#23f3d7"),
    state_pos_border="#000000",
    state_pos_border_hover="#ffffff",

    state_neg_bg=GradientColourLayer("#ff2b24", "#ff6c24"),
    state_neg_border="#000000",
    state_neg_border_hover="#ffffff",

    # Sidebar
    sidebar_bg=GradientColourLayer("#222433", "#15102E"),
    sidebar_text="#cccccc",
    sidebar_bg_btn="transparent",
    sidebar_border="#1e1e1e",
    sidebar_hover_text="#ffffff",
    sidebar_hover_bg="#13151F",
    sidebar_hover_border="#444444",

    # Scrollbars
    scroll_track="#353535",
    scroll_handle="#444444",
    scroll_handle_hover="#93fcee",
    scroll_border="#000000",

    # Data Cards & Progress
    card_progress=GradientColourLayer("#00a0bd", "#23f3d7"),
    card_project_bg=GradientColourLayer("#6e6e6e", "#535353"),
    card_project_text="#ffffff",
    card_project_border="#000000",
    card_project_border_hover="#23f3d7",

    card_task_bg=GradientColourLayer("#222433","#15102E"),
    card_task_text="#ffffff",
    card_task_border="#000000",
    card_task_border_hover="#ffffff",
)

THEME_RETROBRIGHT = Theme(
    name="Retro-Bright",

    # Core surfaces & text
    core_main_bg=GradientColourLayer("#d1c7ff", "#85ccff"),
    core_section_bg=GradientColourLayer("#181818", "#252525"),
    core_panel_bg="",
    core_header_bg=GradientColourLayer("#222433","#15102E"),

    core_text="#ffffff",
    core_buttontext="#ffffff",
    core_hltext="#23f3d7",
    core_border="#000000",

    # Semantic States
    state_neutral_bg=GradientColourLayer("#444444", "#353535"),
    state_neutral_border="#000000",
    state_neutral_border_hover="#ffffff",

    state_pos_bg=GradientColourLayer("#00a0bd", "#23f3d7"),
    state_pos_border="#000000",
    state_pos_border_hover="#ffffff",

    state_neg_bg=GradientColourLayer("#ff2b24", "#ff6c24"),
    state_neg_border="#000000",
    state_neg_border_hover="#ffffff",

    # Sidebar
    sidebar_bg=GradientColourLayer("#222433", "#15102E"),
    sidebar_text="#cccccc",
    sidebar_bg_btn="transparent",
    sidebar_border="#1e1e1e",
    sidebar_hover_text="#ffffff",
    sidebar_hover_bg="#13151F",
    sidebar_hover_border="#444444",

    # Scrollbars
    scroll_track="#353535",
    scroll_handle="#444444",
    scroll_handle_hover="#93fcee",
    scroll_border="#000000",

    # Data Cards & Progress
    card_progress=GradientColourLayer("#00a0bd", "#23f3d7"),
    card_project_bg=GradientColourLayer("#6e6e6e", "#535353"),
    card_project_text="#ffffff",
    card_project_border="#000000",
    card_project_border_hover="#23f3d7",

    card_task_bg=GradientColourLayer("#222433","#15102E"),
    card_task_text="#ffffff",
    card_task_border="#000000",
    card_task_border_hover="#ffffff",
)


# Temporarily commented out the Retrobright theme because I keep changing the values here when trying to test things

# THEME_RETROBRIGHT = Theme(
#     name="Retro-Bright",

#     core_bg_side=GradientColourLayer("#313131", "#1f1f1f"),
#     core_bg_widgets=GradientColourLayer("#181818", "#252525"),
#     core_widgets_gentext="#ffffff",
#     core_widgets_btntext="#ffffff",
#     core_widgets_border="#000000",

#     core_pos_bg=GradientColourLayer("#00a0bd", "#35ffbc"),
#     core_pos_border="#535353",
#     core_pos_border_hover="#ffffff",

#     core_neg_bg=GradientColourLayer("#ff6c24", "#ffa361"),
#     core_neg_border="#535353",
#     core_neg_border_hover="#ffffff",

#     sidebar_neutralbtn="#cccccc",
#     sidebar_neutralbtn_bg="transparent",
#     sidebar_neutralbtn_border="#1e1e1e",
#     sidebar_highlightedbtn="#ffffff",
#     sidebar_highlightedbtn_bg="#1e1e1e",
#     sidebar_highlightedbtn_border="#444444",
#     sidebar_activebtn="#23f3d7",

#     scroll_track="#353535",
#     scroll_handle="#444444",
#     scroll_handle_hover="#93fcee",
#     scroll_border="#000000",

#     project_bg=GradientColourLayer("#6e6e6e", "#535353"),
#     project_text="#ffffff",
#     project_border="#000000",
#     project_border_hover="#23f3d7",
#     project_progress=GradientColourLayer("#00a0bd", "#35ffbc")
# )

THEME_ROYALPURPLE = ""
THEME_AUTUMNORANGE = ""
THEME_OCEANBLUES = ""
THEME_CHERRYBLOSSOM = ""
THEME_HOUSEVERIDIAN = ""
THEME_FIGHTINGGOLD = ""
THEME_VSC = ""
THEME_PYTHON = ""

AVAILABLE_THEMES = {
    "Venture": THEME_DEFAULT,
    "Retro-Bright": THEME_RETROBRIGHT,
    "Royal Purple": THEME_ROYALPURPLE,
    "Autumn Orange": THEME_AUTUMNORANGE,
    "Ocean Blues": THEME_OCEANBLUES,
    "Cherry Blossom": THEME_CHERRYBLOSSOM,
    "House Veridian": THEME_HOUSEVERIDIAN,
    "Fighting Gold": THEME_FIGHTINGGOLD,
    "VSC": THEME_VSC,
    "Python": THEME_PYTHON
}

# AVAILABLE_THEMES = {
#     "Venture": THEME_DEFAULT,
#     "Retro-Bright": THEME_RETROBRIGHT
# }

def get_theme(name: str) -> Theme:
    """Retrieves a theme by name, falling back to default if not found."""
    return AVAILABLE_THEMES.get(name, THEME_DEFAULT)

# THEME_PYTHON = Theme()
# THEME_SPRING = Theme()
# THEME_SUMMER = Theme()
# THEME_AUTUMN = Theme()
# THEME_WINTER = Theme()


# @dataclass(frozen=True)
# class Theme:
#     name: str

#     # Core
#     core_bg_main: GradientColourLayer
#     core_bg_side: GradientColourLayer
#     core_bg_widgets: GradientColourLayer
#     core_bg_lists: str
#     core_widgets_gentext: str
#     core_widgets_btntext: str
#     core_widgets_border: str

#     # Core - For States
#     core_neutral_bg: GradientColourLayer
#     core_neutral_border: str
#     core_neutral_border_hover: str

#     core_pos_bg: GradientColourLayer
#     core_pos_border: str
#     core_pos_border_hover: str

#     core_neg_bg: GradientColourLayer
#     core_neg_border: str
#     core_neg_border_hover: str

#     core_tertiary_bg: GradientColourLayer
#     core_tertiary_border: str
#     core_tertiary_border_hover: str

#     sidebar_neutralbtn: str
#     sidebar_neutralbtn_bg: str
#     sidebar_neutralbtn_border: str
#     sidebar_highlightedbtn: str
#     sidebar_highlightedbtn_bg: str
#     sidebar_highlightedbtn_border: str
#     sidebar_activebtn: str
    
#     scroll_track: str
#     scroll_handle: str
#     scroll_handle_hover: str
#     scroll_border: str

#     # Menu Project List
#     project_bg: GradientColourLayer
#     project_text: str
#     project_border: str
#     project_border_hover: str
#     project_progress: GradientColourLayer

#     # note: for entries with two pairs, if the user wants a flat colour, 
#     # second pair's value just copies the first 
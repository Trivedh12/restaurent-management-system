from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Choice:
    label: str
    price: float


@dataclass
class OptionGroup:
    option_type: str
    prompt: str
    unit_label: str
    choices: List[Choice] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Builder functions - pure functions, price math lives here and ONLY here.
# ---------------------------------------------------------------------------

def portion_choices(single, full, handi, jumbo):
    """biryani-style portion sizes"""
    return [
        Choice("Single", float(single)),
        Choice("Full", float(full)),
        Choice("Handi", float(handi)),
        Choice("Jumbo", float(jumbo)),
    ]


def piece_choices(price_per_piece):
    """naan/roti style - sold in bundles of 2/4/6 pieces"""
    return [Choice(f"{n} Pieces", round(price_per_piece * n, 2)) for n in (2, 4, 6)]


def size_choices(small, medium, large):
    """pizza-style small/medium/large"""
    return [
        Choice("Small", float(small)),
        Choice("Medium", float(medium)),
        Choice("Large", float(large)),
    ]


def volume_choices(ml250, ml500, l1):
    """drink-style volumes"""
    return [
        Choice("250 ml", float(ml250)),
        Choice("500 ml", float(ml500)),
        Choice("1 L", float(l1)),
    ]


def half_full_choices(half, full):
    """rice-style half/full portion"""
    return [
        Choice("Half", float(half)),
        Choice("Full", float(full)),
    ]


def scoop_choices(price_per_scoop):
    """ice-cream style 1/2/3 scoops"""
    return [
        Choice(f"{n} Scoop{'s' if n > 1 else ''}", round(price_per_scoop * n, 2))
        for n in (1, 2, 3)
    ]


# ---------------------------------------------------------------------------
# Registry - maps option_type -> (display prompt, unit label, builder fn)
# To support a whole new KIND of customization later, add one entry here.
# ---------------------------------------------------------------------------

OPTION_TYPES = {
    "biryani": {
        "prompt": "Choose your portion:",
        "unit_label": "Portion",
        "builder": portion_choices,
    },
    "bread": {
        "prompt": "Choose quantity:",
        "unit_label": "Pieces",
        "builder": piece_choices,
    },
    "pizza": {
        "prompt": "Choose size:",
        "unit_label": "Size",
        "builder": size_choices,
    },
    "drink": {
        "prompt": "Choose size:",
        "unit_label": "Size",
        "builder": volume_choices,
    },
    "rice": {
        "prompt": "Choose portion:",
        "unit_label": "Portion",
        "builder": half_full_choices,
    },
    "scoop": {
        "prompt": "Choose:",
        "unit_label": "Scoops",
        "builder": scoop_choices,
    },
}


def build_option_group(menu_item) -> Optional[OptionGroup]:
    """
    Turn a MenuItem's stored option_type/option_args into a ready OptionGroup.
    Returns None if the item has no special options (plain qty item).
    """
    if not menu_item.option_type:
        return None

    spec = OPTION_TYPES.get(menu_item.option_type)
    if not spec:
        return None

    choices = spec["builder"](*menu_item.option_args)
    return OptionGroup(
        option_type=menu_item.option_type,
        prompt=spec["prompt"],
        unit_label=spec["unit_label"],
        choices=choices,
    )


def available_option_types():
    return list(OPTION_TYPES.keys())

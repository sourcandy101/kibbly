"""Meal plans in the chat: calculated by engines/nutrition.py and written from a template.

The model is never involved, so it cannot change a number (the owner's rule: no calculation and no
invention by the model). The plan is a suggestion the owner confirms in Dogs > Meal times.
"""

from kibbly_ai.engines.nutrition import DEFAULT_KCAL_PER_KG, feeding_plan
from kibbly_ai.language.routing import mentioned_dogs

DEFAULTS = {"activity": "medium", "body_condition": "ideal", "meals_per_day": 2}


def _plan_line(dog: dict, kcal_per_kg):
    """One dog's plan as text, plus whether the default food energy was assumed."""
    missing = [label for key, label in (("weight_kg", "weight"), ("age_months", "birth month")) if dog.get(key) is None]
    if missing:
        return f"For {dog['name']} I need the {' and '.join(missing)}; add it in Dogs, then Profile.", False
    meals_per_day = min(4, max(1, int(dog.get("meals_per_day") or DEFAULTS["meals_per_day"])))
    plan = feeding_plan(
        weight_kg=float(dog["weight_kg"]),
        age_months=int(dog["age_months"]),
        neutered=bool(dog.get("neutered", True)),
        activity=dog.get("activity") or DEFAULTS["activity"],
        body_condition=dog.get("body_condition") or DEFAULTS["body_condition"],
        meals_per_day=meals_per_day,
        kcal_per_kg=kcal_per_kg,
    )
    meals = "\n".join(f"  {m.label} {m.local_time}: {m.grams} g" for m in plan.meals)
    count = len(plan.meals)
    line = (f"{dog['name']}: {plan.daily_total_grams} g a day in {count} meal{'s' if count > 1 else ''} "
            f"(about {plan.daily_energy_kcal} kcal)\n{meals}")
    # Keep the engine's notes about growth and weight; the vet line and the food energy note are handled once below.
    extra = [n for n in plan.notes if n.startswith(("Growing dog", "Set for", "Set a little"))]
    if extra:
        line += "\n  " + " ".join(extra)
    return line, plan.kcal_source == "default"


def plan_reply(question: str, dogs: list, kcal_per_kg: int = None) -> str:
    """The chat answer for a meal plan question: every named dog, or all dogs if none is named."""
    named = mentioned_dogs(question, [d.get("name", "") for d in dogs if d.get("name")])
    targets = [d for d in dogs if d.get("name") in named] or list(dogs)
    if not targets:
        return "Add a dog in the Dogs tab first, then I can suggest a meal plan for it."
    lines, default_energy = [], False
    for dog in targets:
        line, assumed = _plan_line(dog, kcal_per_kg)
        lines.append(line)
        default_energy = default_energy or assumed
    who = targets[0]["name"] if len(targets) == 1 else "your dogs"
    text = f"Here's Kibbly's suggested meal plan for {who}, from weight, age and activity:\n\n" + "\n\n".join(lines)
    if default_energy:
        text += (f"\n\nThe food's energy isn't set, so I assumed {DEFAULT_KCAL_PER_KG} kcal per kg; "
                 "the exact value on the bag makes it more precise.")
    return text + "\n\nYou can confirm or change it in Dogs, then Meal times."

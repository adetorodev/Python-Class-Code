"""
macro.py

Save and load macro files.
"""

import json



def save_macro(
    filename,
    events
):
    """
    Save events into JSON.
    """


    with open(
        filename,
        "w"
    ) as file:

        json.dump(
            events,
            file,
            indent=4
        )




def load_macro(
    filename
):
    """
    Load macro from JSON.
    """


    with open(
        filename,
        "r"
    ) as file:

        return json.load(file)
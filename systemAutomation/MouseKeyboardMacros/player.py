"""
player.py

Runs recorded macros.
"""

import pyautogui
import time



class Player:
    """
    Plays recorded automation actions.
    """



    def __init__(
        self,
        events
    ):
        """
        Receive macro events.
        """

        self.events = events



    def play(self):
        """
        Execute all actions.
        """


        previous = None


        for event in self.events:


            if previous:


                delay = (
                    event["time"]
                    -
                    previous
                )

                time.sleep(
                    min(delay,2)
                )


            if event["type"]=="click":


                pyautogui.click(
                    event["x"],
                    event["y"]
                )


            elif event["type"]=="keyboard":


                key = event["key"]


                if len(key)==1:

                    pyautogui.write(
                        key
                    )


            previous = event["time"]
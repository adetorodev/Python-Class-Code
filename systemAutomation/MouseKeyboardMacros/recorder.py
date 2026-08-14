"""
recorder.py

Records mouse and keyboard actions.
"""

from pynput import mouse, keyboard
import time


class Recorder:
    """
    Records user input actions.

    Stores:
    - mouse clicks
    - keyboard presses
    """


    def __init__(self):
        """
        Initialize recorder.
        """

        self.events = []

        self.running = False

        self.mouse_listener = None

        self.keyboard_listener = None



    def start(self):
        """
        Start recording mouse and keyboard.
        """

        self.events.clear()

        self.running = True


        self.mouse_listener = mouse.Listener(
            on_click=self.mouse_click
        )


        self.keyboard_listener = keyboard.Listener(
            on_press=self.key_press
        )


        self.mouse_listener.start()

        self.keyboard_listener.start()



    def stop(self):
        """
        Stop recording.
        """

        self.running = False


        if self.mouse_listener:

            self.mouse_listener.stop()


        if self.keyboard_listener:

            self.keyboard_listener.stop()



    def mouse_click(
        self,
        x,
        y,
        button,
        pressed
    ):
        """
        Capture mouse clicks.
        """

        if pressed and self.running:

            self.events.append(
                {
                    "type":"click",
                    "x":x,
                    "y":y,
                    "button":str(button),
                    "time":time.time()
                }
            )



    def key_press(
        self,
        key
    ):
        """
        Capture keyboard presses.
        """

        if self.running:

            try:

                value = key.char

            except:

                value = str(key)


            self.events.append(
                {
                    "type":"keyboard",
                    "key":value,
                    "time":time.time()
                }
            )
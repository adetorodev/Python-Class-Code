"""
main.py

Mouse Keyboard Macro GUI.
"""


import tkinter as tk

from tkinter import filedialog

from recorder import Recorder

from player import Player

from macro import save_macro, load_macro



class MacroApp:
    """
    Tkinter Macro Application.
    """



    def __init__(
        self,
        root
    ):

        self.root = root

        self.root.title(
            "Mouse Keyboard Macro"
        )

        self.root.geometry(
            "500x400"
        )


        self.recorder = Recorder()

        self.events=[]



        self.create_ui()



    def create_ui(self):
        """
        Create application widgets.
        """


        self.status=tk.Label(
            self.root,
            text="Ready"
        )

        self.status.pack(
            pady=20
        )



        tk.Button(
            self.root,
            text="Start Recording",
            command=self.start_recording
        ).pack(
            pady=5
        )



        tk.Button(
            self.root,
            text="Stop Recording",
            command=self.stop_recording
        ).pack(
            pady=5
        )



        tk.Button(
            self.root,
            text="Save Macro",
            command=self.save
        ).pack(
            pady=5
        )



        tk.Button(
            self.root,
            text="Load Macro",
            command=self.load
        ).pack(
            pady=5
        )



        tk.Button(
            self.root,
            text="Run Macro",
            command=self.run
        ).pack(
            pady=5
        )




    def start_recording(self):

        self.status.config(
            text="Recording..."
        )

        self.recorder.start()




    def stop_recording(self):

        self.recorder.stop()

        self.events=self.recorder.events


        self.status.config(
            text=f"Recorded {len(self.events)} actions"
        )




    def save(self):

        filename=filedialog.asksaveasfilename(
            defaultextension=".json"
        )


        if filename:

            save_macro(
                filename,
                self.events
            )



    def load(self):

        filename=filedialog.askopenfilename()


        if filename:

            self.events=load_macro(
                filename
            )


            self.status.config(
                text="Macro Loaded"
            )




    def run(self):

        player=Player(
            self.events
        )

        player.play()




if __name__=="__main__":


    root=tk.Tk()


    app=MacroApp(
        root
    )


    root.mainloop()
"""
Windows Remote Shutdown Controller GUI.
"""


import tkinter as tk

from tkinter import messagebox

import socket


from config import SERVER_HOST,SERVER_PORT



def send(command):
    """
    Send Windows command.
    """


    password = password_box.get()



    try:


        connection = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )


        connection.connect(
            (
                SERVER_HOST,
                SERVER_PORT
            )
        )



        payload = (
            password
            +
            "|"
            +
            command
        )



        connection.send(
            payload.encode()
        )



        response = (
            connection
            .recv(1024)
            .decode()
        )



        messagebox.showinfo(
            "Response",
            response
        )


        connection.close()



    except Exception as e:


        messagebox.showerror(
            "Error",
            str(e)
        )




window = tk.Tk()


window.title(
    "Windows Remote Controller"
)


window.geometry(
    "400x500"
)



tk.Label(
    window,
    text="Windows PC Controller",
    font=("Arial",18)
).pack(
    pady=20
)



password_box=tk.Entry(
    window,
    show="*"
)


password_box.pack()



actions=[

("Shutdown","shutdown"),

("Restart","restart"),

("Logout","logout"),

("Lock PC","lock"),

("Sleep","sleep"),

("Hibernate","hibernate"),

("Cancel Shutdown","cancel")

]



for title,cmd in actions:


    tk.Button(
        window,
        text=title,
        width=25,
        command=lambda c=cmd:send(c)
    ).pack(
        pady=5
    )



window.mainloop()
"""
Windows Remote Shutdown Server.

Runs on the target Windows PC
and waits for remote commands.
"""


import socket

import windows_control

from security import authenticate

from config import SERVER_HOST, SERVER_PORT



def execute(command):
    """
    Execute Windows command.

    Args:
        command:
            Remote action.
    """


    commands = {


        "shutdown":
            windows_control.shutdown,


        "restart":
            windows_control.restart,


        "logout":
            windows_control.logout,


        "cancel":
            windows_control.cancel_shutdown,


        "lock":
            windows_control.lock,


        "sleep":
            windows_control.sleep,


        "hibernate":
            windows_control.hibernate

    }



    action = commands.get(command)



    if action:

        action()



def start_server():
    """
    Start Windows remote agent.
    """


    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )


    server.bind(
        (
            SERVER_HOST,
            SERVER_PORT
        )
    )


    server.listen(5)



    print(
        "Windows Remote Agent Started..."
    )



    while True:


        client,address = server.accept()



        data = (
            client
            .recv(1024)
            .decode()
        )



        password,command = data.split("|")



        if authenticate(password):


            execute(command)



            client.send(
                b"Success"
            )


        else:


            client.send(
                b"Access Denied"
            )



        client.close()



if __name__ == "__main__":

    start_server()
"""
Windows system automation module.

Provides Windows shutdown,
restart, logout, sleep, lock,
and hibernate operations.
"""


import os
import subprocess
import platform



def check_windows():
    """
    Verify that the system is Windows.

    Returns:
        bool:
            True if running Windows.
    """

    return platform.system() == "Windows"



def shutdown():
    """
    Shutdown Windows immediately.
    """

    if check_windows():

        os.system(
            "shutdown /s /t 0"
        )



def restart():
    """
    Restart Windows immediately.
    """

    if check_windows():

        os.system(
            "shutdown /r /t 0"
        )



def logout():
    """
    Log out current Windows user.
    """

    if check_windows():

        os.system(
            "shutdown /l"
        )



def cancel_shutdown():
    """
    Cancel scheduled Windows shutdown.
    """

    if check_windows():

        os.system(
            "shutdown /a"
        )



def lock():
    """
    Lock Windows workstation.

    Equivalent to:
    Windows + L
    """

    if check_windows():

        subprocess.call(
            [
                "rundll32.exe",
                "user32.dll,LockWorkStation"
            ]
        )



def sleep():
    """
    Put Windows computer into sleep mode.
    """

    if check_windows():

        subprocess.call(
            [
                "rundll32.exe",
                "powrprof.dll,SetSuspendState",
                "0,1,0"
            ]
        )



def hibernate():
    """
    Hibernate Windows computer.
    """

    if check_windows():

        os.system(
            "shutdown /h"
        )
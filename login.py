import requests
import time
import pickle
import random
import functions
import homepage
import tkinter as tk
from PIL import ImageTk, Image
import db
import os

filename = 'user.info'


def sessionLogin():
    global filename
    try:
        credentials = pickle.load(open(filename, "rb"))
        info = db.get_user_by_token(credentials[0])
        if info and (credentials[1] == info.get('username')) and (credentials[2] == info.get('password')):
            loggedIn(credentials[0], credentials[1], credentials[2])
            return True
        else:
            return False
    except Exception:
        # Any error reading session file or DB lookup -> no session
        return False


def loginScreen():
    def clearCredentials():
        username.delete(0, tk.END)
        password.delete(0, tk.END)

    def PassError(message):
        global passmessage
        try:
            passmessage.set(message)
        except Exception:
            passmessage = tk.StringVar()
            tk.Label(root, textvariable=passmessage, bg="#36393f", fg="RED", wraplength=password.winfo_width()).grid(row=5, column=1)
            passmessage.set(message)

    def UNameError(message):
        global errormessage
        try:
            errormessage.set(message)
        except Exception:
            errormessage = tk.StringVar()
            tk.Label(root, textvariable=errormessage, bg="#36393f", fg="RED", wraplength=username.winfo_width()).grid(row=3, column=1)
            errormessage.set(message)

    def BasicChecks():
        global errormessage, passmessage
        output = True
        if username.get() == "":
            UNameError("Please enter a username")
            output = False
        elif len(username.get()) > 32:
            UNameError("Username can not be more than 32 charectors long")
            output = False
        elif len(username.get()) < 3:
            UNameError("Username must be at least 3 charectors long")
            output = False
        elif not functions.isAlphaNumeric(username.get()):
            UNameError("Username must be alphanumeric")
            output = False
        if password.get() == "":
            PassError("Please enter a password")
            output = False
        elif len(password.get()) < 8:
            PassError("Password must be at least 8 charectors long")
            output = False
        elif len(password.get()) > 64:
            PassError("Password cannot be more than 32 charectors")
            output = False
        return output

    def registerChecks():
        if not BasicChecks():
            return False
        else:
            existing = db.get_user_by_username(username.get())
            if existing:
                UNameError("This username is taken")
                return False
            else:
                return True

    def register():
        if not registerChecks():
            return
        else:
            token = "".join([random.choice(list("QWERTYUIOPASDFGHJKLZXCVBNM1234567890")) for x in range(32)])
            db.insert_user(token, username.get(), password.get(), requests.get('https://api.ipify.org').text, time.time(), time.time(), 0.0)
            tk.Label(root, text=str("registered as " + username.get() + "! now re-enter your credentials to sign-in"), bg="#36393f", fg="WHITE", wraplength=150).grid(row=7, column=0, columnspan=2)
            clearCredentials()

    def loginChecks():
        if not BasicChecks():
            return False
        else:
            user = db.get_user_by_username(username.get())
            if not user:
                # perform a case-insensitive check
                conn = db.get_conn()
                cur = conn.cursor()
                cur.execute("select username from users")
                users = [x[0] for x in cur.fetchall()]
                conn.close()
                if username.get().lower() not in [u.lower() for u in users]:
                    UNameError("This username is not registered")
                    return False
                else:
                    UNameError("Usernames are case-sensitive")
                    return False
            else:
                return True

    def login():
        if loginChecks():
            user = db.get_user_by_username(username.get())
            if not user:
                PassError("Invalid Credentials, Username or password is wrong")
                return
            if password.get() == user.get('password'):
                db.update_user_lastjoin(user.get('token'), time.time(), requests.get('https://api.ipify.org').text)
                clearCredentials()
                root.destroy()
                loggedIn(user.get('token'), user.get('username'), user.get('password'))
            else:
                PassError("Invalid Credentials, Username or password is wrong")

    root = tk.Tk()
    root.title("Login Or Register")
    root.geometry("500x500")
    ico_path = None
    base = os.path.dirname(__file__)
    assets_ico = os.path.join(base, 'assets', 'icon.ico')
    alt_ico = os.path.join(base, 'discord.ico')
    if os.path.exists(assets_ico):
        ico_path = assets_ico
    elif os.path.exists(alt_ico):
        ico_path = alt_ico
    if ico_path:
        try:
            root.iconbitmap(ico_path)
        except Exception:
            pass
    root.config(bg="#36393f")

    ULabel = tk.StringVar()
    ULabel.set("Enter your username here - ")

    logo_img = ImageTk.PhotoImage(Image.open("assets/icon.png"))
    tk.Label(root, image=logo_img, bg="#36393f", borderwidth=10).grid(row=0, column=0, columnspan=2)

    text_img = ImageTk.PhotoImage(Image.open("assets/logintext.png"))
    tk.Label(root, image=text_img, bg="#36393f", borderwidth=20).grid(row=1, column=0, columnspan=2)

    tk.Label(root, textvariable=ULabel, bg="#36393f", fg="#d7d7d7", font="Terminal").grid(row=2, column=0)
    username = tk.Entry(root, bg="#40444b", fg="#d7d7d7", width=25)
    username.grid(row=2, column=1, sticky=(tk.W, tk.E))

    tk.Label(root, text="Enter your password here - ", bg="#36393f", fg="#d7d7d7", font="Terminal", borderwidth=10).grid(row=4, column=0)
    password = tk.Entry(root, bg="#40444b", fg="#d7d7d7", show="*")
    password.grid(row=4, column=1, sticky=(tk.W, tk.E))

    tk.Button(root, text="Sign in", font="Calibri 12 bold", bg="#5865f2", fg="WHITE", command=login).grid(row=6, column=0, columnspan=1)

    tk.Button(root, text="Register", bg="#36393f", fg="#d1ddde", font="Calibri 12 bold", command=register).grid(row=6, column=0, sticky=(tk.E), columnspan=1)

    root.mainloop()


def loggedIn(token, username, password):
    pickle.dump([token, username, password], open(filename, "wb"))
    homepage.buildWindow(token)


if not sessionLogin():
    loginScreen()
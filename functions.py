import db


def getName(token):
    """Return username for a token. If DB isn't available, return a safe placeholder."""
    row = db.get_user_by_token(token)
    if row:
        return row.get('username')
    try:
        return str(token)[:16]
    except Exception:
        return "Unknown"

def isAlphaNumeric(string):
    output = True
    for i in string.lower():
        if i in list("qwertyuiopasdfghjklzxcvbnm0123456789_"):
            pass
        else:
            output = False
            break
    return output


def getToken(name):
    row = db.get_user_by_username(name)
    if row:
        return row.get('token')
    return None
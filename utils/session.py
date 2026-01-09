_current_user = None

def set_current_user(username: str):
    global _current_user
    _current_user = username

def get_current_user():
    return _current_user

import hashlib

SECRET = "hardcoded-secret"

def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

def dangerous_eval(data):
    return eval(data)

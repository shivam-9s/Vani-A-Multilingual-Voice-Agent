"""Provision an account from a trusted administrator terminal."""
import argparse
import getpass
import os
import uuid
import psycopg
from argon2 import PasswordHasher
from backend.api.support import Credentials

parser = argparse.ArgumentParser()
parser.add_argument("username")
parser.add_argument("--staff",action="store_true")
args = parser.parse_args()
data = Credentials(username=args.username,password=getpass.getpass("Password (12+ characters): "))
hashed = PasswordHasher(memory_cost=19456,time_cost=2,parallelism=1).hash(data.password.get_secret_value())
with psycopg.connect(os.environ["VANI_ADMIN_URL"]) as db:
    db.execute("INSERT INTO vani_accounts VALUES (%s,%s,%s,%s,true)",(uuid.uuid4(),data.username,hashed,args.staff))

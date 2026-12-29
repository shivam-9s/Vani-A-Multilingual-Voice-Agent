import os
import unittest
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.app import app


@unittest.skipUnless(os.getenv("VANI_TEST_POSTGRES")=="local-ci","requires disposable PostgreSQL")
class SupportTest(unittest.TestCase):
    def test_support(self):
        import psycopg
        from argon2 import PasswordHasher
        url=os.environ["VANI_DATABASE_URL"]
        self.assertTrue(url.startswith("postgresql://postgres:postgres@localhost:5432/vani_test"))
        password="local-ci-passphrase"
        hashed=PasswordHasher(memory_cost=19456,time_cost=2,parallelism=1).hash(password)
        with psycopg.connect(url) as db:
            for name in ("alice","bob","operator"):
                uid=uuid4()
                db.execute("INSERT INTO vani_accounts VALUES (%s,%s,%s,%s,true)",(uid,name,hashed,name=="operator"))
                if name=="alice":
                    db.execute("INSERT INTO vani_orders(id,account,status) VALUES ('ORD7777',%s,'processing')",(uid,))
        with TestClient(app) as client:
            def login(name):
                res=client.post("/support/login",json=dict(username=name,password=password))
                self.assertEqual(res.status_code,200,res.text)
                return {"Authorization":"Bearer "+res.json()["token"]}
            alice,bob,staff=map(login,("alice","bob","operator"))
            def post(path,headers,**data):
                return client.post("/support/"+path,json=data,headers=headers)
            self.assertEqual(client.get("/support/orders?order_id=ORD7777",headers=bob).json(),[])
            self.assertEqual(client.get("/support/orders?order_id=ORD7777",headers=alice).json()[0]["id"],"ORD7777")
            self.assertEqual(client.get("/support/orders",headers=bob).json(),[])
            self.assertEqual(post("orders/ORD7777/cancel",bob,confirm_order_id="ORD7777").status_code,409)
            self.assertEqual(post("orders/ORD7777/cancel",alice,confirm_order_id="ORD7777").status_code,200)
            case=dict(kind="refund",order_id="ORD7777",message="refund review")
            self.assertEqual(post("cases",alice,**case).status_code,201)
            self.assertEqual(post("cases",alice,**case).status_code,409)
            path="cases/"+post("cases",alice,kind="human",message="need help").json()["id"]
            self.assertEqual(post(path,bob).status_code,403)
            self.assertEqual(post(path,staff).json()["state"],"assigned")
            self.assertEqual(post(path,staff,reply="resolved").json()["state"],"closed")
            self.assertEqual(client.get("/support/analytics",headers=staff).status_code,200)
            self.assertEqual(client.get("/support/analytics",headers=bob).status_code,403)
            post("logout",alice)
            self.assertEqual(client.get("/support/orders",headers=alice).status_code,401)

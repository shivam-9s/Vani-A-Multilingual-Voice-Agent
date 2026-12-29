"""Small end-to-end sample against the project's public demo only."""
import subprocess
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import median
import httpx
from playwright.sync_api import sync_playwright

URL="https://vani-support-shivam.onrender.com"
with httpx.Client(base_url=URL,timeout=70) as client:
    for _ in range(35):
        try:
            if "Home & Chat" in client.get("/").text and client.get("/ready").json().get("status")=="ready":
                break
        except (ValueError,httpx.HTTPError):
            pass
        time.sleep(10)
    else:
        raise RuntimeError("Deployment not ready")
    db_code=client.get("/support/orders").status_code
    print("Account endpoint status",db_code)

    def conversation(i):
        session={"X-Session-ID":secrets.token_hex(16)}
        def message(text):
            start=time.monotonic()
            resp=client.post("/assistant",headers=session,json={"text":text})
            resp.raise_for_status()
            return resp.json()["response"],time.monotonic()-start
        a,x=message("cancel order ORD1345")
        b,y=message("yes" if i%2 else "no")
        c,z=message("track ORD1345")
        assert "yes or no" in a and ("cancelled" if i%2 else "processing") in c
        client.delete("/session",headers=session).raise_for_status()
        return [x,y,z]
    with ThreadPoolExecutor(max_workers=3) as pool:
        times=sorted(t for batch in pool.map(conversation,range(8)) for t in batch)
        print("LIVE requests",len(times),"median ms",round(median(times)*1000),"p95 ms",round(times[-2]*1000))
    res=client.post("/knowledge",json={"text":"पुरानी खरीद दिखाओ"})
    print("Knowledge endpoint",res.status_code)
    res.raise_for_status()

with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (390,1280):
        page=browser.new_page(viewport={"width":width,"height":850})
        page.goto(URL,timeout=60000)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.get_by_role("button",name="Hinglish",exact=True).click()
        page.get_by_text("Mera order kaha hai?",exact=True).wait_for()
        page.get_by_text("Start Chat",exact=True).click()
        page.get_by_role("link",name="Home",exact=True).click()
        page.get_by_text("Start Chat",exact=True).click()
        page.get_by_placeholder("Message VANI...").fill("track ORD1345")
        page.get_by_placeholder("Message VANI...").press("Enter")
        page.get_by_text("Details", exact=True).wait_for(timeout=30000)
        print("Chat response", page.get_by_role("log").inner_text()[:160])
        page.get_by_text("Simulation · Order ORD1345 is processing.",exact=True).wait_for(timeout=30000)
        for prompt, reply in [("Track by order.", "What’s the order ID?"),
                              ("20123.", "Order 20123 is processing."),
                              ("cancel it.", "Cancel order 20123?"),
                              ("1, 2, 3.", "Cancel order 123?"),
                              ("0123.", "Cancel order 0123?"),
                              ("Yes.", "Order 0123 cancelled.")]:
            field=page.get_by_placeholder("Message VANI...")
            field.fill(prompt)
            field.press("Enter")
            page.get_by_text(reply).wait_for(timeout=15000)
        print("Order correction passed",width)
        page.get_by_role("button",name="Features").click()
        page.get_by_text("Order tracking",exact=True).wait_for()
        page.get_by_role("button",name="Close features").click()
        page.get_by_role("link",name="Account and human support").click()
        page.get_by_text("Sign in",exact=True).wait_for()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.get_by_role("link",name="Home",exact=True).click()
        page.get_by_text("Talk to VANI.",exact=True).wait_for()
        print("LIVE browser passed",width)
        page.close()
    browser.close()

with httpx.Client(base_url=URL,timeout=100) as client:
    for voice, phrase in [("en","where is my order"),("hi","मेरा ऑर्डर कहाँ है"),("hi","मेरा ऑर्डर कैंसल करो")]:
        sample=subprocess.check_output(["espeak-ng","--stdout","-s","135","-v",voice,phrase])
        response=client.post("/speech-to-text",params={"language":voice},files={"file":("synthetic.wav",sample,"audio/wav")})
        print("SYNTHETIC",voice,response.status_code,response.text[:200])
        if response.status_code==422 and voice=="hi":
            assert "transcript" not in response.json()
            print("RECOGNITION FAILED: retry requested, no transcript returned")
            continue
        response.raise_for_status()
        if voice=="hi":
            assert any("ऀ" <= c <= "ॿ" for c in response.json()["transcript"])

assert db_code == 401, db_code

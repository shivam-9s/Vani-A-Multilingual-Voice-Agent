import {Header,Signal} from "../Studio";
import {FiLock,FiArrowRight} from "react-icons/fi";
import { useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

const box = "rounded-xl border border-slate-700 bg-slate-900 px-4 py-3";
const button = "rounded-xl bg-cyan-300 px-4 py-3 font-semibold text-slate-950 disabled:opacity-50";

export default function Support() {
  const [search,setSearch]=useState("");
  const [auth, setAuth] = useState(null);
  const [data, setData] = useState(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function run(path, payload) {
    if (busy) return;
    setBusy(true);
    setMessage("");
    try {
      let current = auth;
      if (!current) {
        current = (await api.post("/support/login", payload)).data;
        setAuth(current);
      }
      const config = {headers: {Authorization: "Bearer " + current.token}};
      if (path) await api.post("/support/" + path, payload, config);
      if (path === "logout") return;
      const get = async key => (await api.get("/support/" + key, config)).data;
      setData({orders: await get("orders?order_id="+encodeURIComponent(search.trim())), cases: await get("cases"),
               stats: current.staff ? await get("analytics") : null});
      if (path === "cases") setMessage("Request queued for review. No payment has been issued.");
    } catch (e) {
      if (e.response?.status === 401) { setAuth(null); setData(null); }
      const detail = e.response?.data?.detail;
      setMessage(typeof detail === "string" ? detail : "Check your entries and try again.");
    } finally {
      if (path === "logout") { setAuth(null); setData(null); }
      setBusy(false);
    }
  }
  function form(e) {
    e.preventDefault();
    const values = Object.fromEntries(new FormData(e.currentTarget));
    if (!values.order_id) delete values.order_id;
    run(auth ? "cases" : "", values);
    e.currentTarget.reset();
  }

  return <main className="studio"><Header/>
    <section className={auth?"dashboard":"signin"}>
      {!auth && <aside><Signal/><h2>VANI <em>Support</em></h2></aside>}
      {!auth ? <form onSubmit={form}>
        <FiLock className="lock"/><h1>Welcome back</h1>
        <p>Access your orders and support requests.</p>
        <label>Username<input name="username" placeholder="Username" autoComplete="username" required /></label>
        <label>Password<input name="password" type="password" autoComplete="current-password" placeholder="Password" required minLength={12} /></label>
        {message && <p role="alert">{message}</p>}
        <button className="primary" disabled={busy}>{busy?"Signing in…":"Sign in"} <FiArrowRight/></button>
        <Link to="/chat">Back to chat</Link>
      </form> : <>
        <h1>Account support</h1>
        {message && <p role="status">{message}</p>}
        <div className="flex gap-4"><button disabled={busy} onClick={()=>run("")}>Refresh</button>
          <button disabled={busy} onClick={()=>run("logout",{})}>Sign out</button></div>
        {data?.stats && <section className={box}>
          <h2 className="font-semibold text-cyan-200">Operations · current process</h2>
          <div className="overflow-auto"><table className="w-full text-left text-sm"><thead>
            <tr><th>Route</th><th>Calls</th><th>5xx</th><th>Mean ms</th></tr></thead>
            <tbody>{data.stats.requests.map(r=><tr key={r.route}><td>{r.route}</td><td>{r.requests}</td><td>{r.errors}</td><td>{r.mean_ms}</td></tr>)}</tbody></table></div>
          {data.stats.cases.map(r=><p key={r.kind+r.state}>{r.kind} · {r.state} · {r.total}</p>)}
        </section>}
        <h2>My orders</h2>
        <form className="search" onSubmit={e=>{e.preventDefault();run("")}}>
          <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Order ID" aria-label="Order ID"/>
          <button className="primary" disabled={busy}>Search</button>
        </form>
        {data?.orders.length===0 && <p>No matching orders in this account.</p>}
        {data?.orders.map(o=><article className={box} key={o.id}>{o.id} · {o.status}
          {o.status==="processing" && <button disabled={busy} className="ml-4 text-rose-300" onClick={()=>{
            if (window.prompt("Type "+o.id+" to cancel this order") === o.id)
              run("orders/"+encodeURIComponent(o.id)+"/cancel",{confirm_order_id:o.id});
          }}>Cancel order</button>}</article>)}
        <form className="grid gap-3" onSubmit={form}>
          <select name="kind" className={box}><option value="human">Request a human agent</option>
            <option value="complaint">Complaint</option><option value="refund">Refund review</option></select>
          <input name="order_id" className={box} placeholder="Order ID (required for refund)" />
          <textarea name="message" className={box} required minLength={3} maxLength={1000} placeholder="Describe your issue without passwords or card details" />
          <button className={button} disabled={busy}>Submit request</button>
        </form>
        <h2 className="text-xl">Support requests</h2>
        {data?.cases.map(c=><article className={box} key={c.id}>
          <p className="text-cyan-200">{c.kind} · {c.state} · {c.order_id}</p>
          <p className="break-words">{c.message}</p><p>{c.reply}</p>
          {auth.staff && c.state!=="closed" && <button className="underline" disabled={busy} onClick={()=>{
            if(c.state==="open") run("cases/"+c.id,{});
            else {const reply=window.prompt("Resolution for the customer"); if(reply) run("cases/"+c.id,{reply});}
          }}>{c.state==="open" ? "Assign to me" : "Reply and close"}</button>}
        </article>)}
      </>}
    </section>
  </main>;
}

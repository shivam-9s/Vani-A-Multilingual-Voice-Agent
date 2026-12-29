import Support from "./pages/Support";
import { Routes, Route } from "react-router-dom";

import Home from "./pages/Home";
import Chat from "./pages/Chat";
import About from "./pages/About";

function App() {
  return (
    <Routes>

      <Route path="/" element={<Home />} />

      <Route path="/chat" element={<Chat />} />

      <Route path="/about" element={<About />} />
      <Route path="/account" element={<Support />} />

    </Routes>
  );
}

export default App;

import Navbar from "../components/Layout/Navbar";
import Hero from "../components/Common/Hero";
import FeatureCard from "../components/Common/FeatureCard";

function Home() {
  return (
    <div className="bg-slate-900 min-h-screen">

      <Navbar />

      <Hero />

      <section className="max-w-6xl mx-auto grid md:grid-cols-2 lg:grid-cols-4 gap-8 px-6 pb-20">

        <FeatureCard
          title="Intent Classification"
          description="Seven trained order and delivery categories."
        />

        <FeatureCard
          title="Entity Extraction"
          description="Extract Order IDs, Emails, Cities and more."
        />

        <FeatureCard
          title="FastAPI Backend"
          description="Try a sample order without signing in."
        />

        <FeatureCard
          title="Multilingual"
          description="English, Hindi and Hinglish support."
        />

      </section>

    </div>
  );
}

export default Home;

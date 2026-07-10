function FeatureCard({ title, description }) {
  return (
    <div className="bg-slate-800 rounded-2xl p-6 shadow-lg hover:scale-105 transition">

      <h2 className="text-xl font-semibold text-cyan-400">

        {title}

      </h2>

      <p className="mt-3 text-gray-400">

        {description}

      </p>

    </div>
  );
}

export default FeatureCard;
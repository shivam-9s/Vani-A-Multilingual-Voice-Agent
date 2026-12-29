import {
    FaBullseye,
    FaChartLine,
    FaTags
} from "react-icons/fa";

function ChatInfo({ result }) {

    if (!result) return null;

    return (

        <div className="grid md:grid-cols-3 gap-4 bg-slate-800 border-t border-slate-700 p-5">

            {/* Intent */}

            <div className="bg-slate-900 rounded-2xl p-5 shadow-lg">

                <div className="flex items-center gap-2 mb-3">

                    <FaBullseye className="text-cyan-400" />

                    <h3 className="font-semibold text-cyan-400">

                        Intent

                    </h3>

                </div>

                <p className="text-lg font-medium text-white">

                    {result.intent}

                </p>

            </div>

            {/* Confidence */}

            <div className="bg-slate-900 rounded-2xl p-5 shadow-lg">

                <div className="flex items-center gap-2 mb-3">

                    <FaChartLine className="text-green-400" />

                    <h3 className="font-semibold text-green-400">

                        Confidence

                    </h3>

                </div>

                <p className="text-lg font-medium text-white">

                    {result.confidence == null ? "Guided" : result.confidence + "%"}

                </p>

            </div>

            {/* Entities */}

            <div className="bg-slate-900 rounded-2xl p-5 shadow-lg">

                <div className="flex items-center gap-2 mb-3">

                    <FaTags className="text-yellow-400" />

                    <h3 className="font-semibold text-yellow-400">

                        Entities

                    </h3>

                </div>

                {

                    Object.keys(result.entities || {}).length === 0 ? (

                        <p className="text-gray-400">

                            None

                        </p>

                    ) : (

                        <div className="flex flex-wrap gap-2">

                            {

                                Object.entries(result.entities).map(

                                    ([key, value]) => (

                                        <div

                                            key={key}

                                            className="bg-slate-800 rounded-lg px-3 py-2 border border-slate-700"

                                        >

                                            <p className="text-xs text-gray-400">

                                                {key}

                                            </p>

                                            <p className="text-white font-medium">

                                                {value}

                                            </p>

                                        </div>

                                    )

                                )

                            }

                        </div>

                    )

                }

            </div>

        </div>

    );

}

export default ChatInfo;

import { useState } from "react";

export default function Parameters() {

  const [config, setConfig] = useState({
    high: "0.186",
    low: "1e-08",
    qnty: "123",
    exc: "NYSE",
    curr: "USD",
    gap: "120s"
  });

  const jsonPreview = {
    stock_name: "IBM",
    currency: config.curr,
    low_bracket_difference: config.low,
    high_bracket_difference: config.high,
    buy_qty: 1,
    exchange: config.exc,
    duration: 120
  };

  return (
    <div className="bg-[#3e465b] rounded-xl p-3 w-full flex gap-12 text-white h-full">

      {/* LEFT PANEL */}
      <div className="w-[150px]">

        <h2 className="text-[10px] mb-1">
          Parameters
        </h2>

        {/* Bracket Difference */}
        <p className="text-gray-300 text-[10px] mb-0 ml-2">
          Bracket Difference
        </p>

        <div className="flex items-center gap-2 mb-1">
          <span className="w-12 text-[9px] ml-4">High</span>
          <input
            value={config.high}
            onChange={(e) =>
              setConfig({ ...config, high: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

        <div className="flex items-center gap-2 mb-1 ">
          <span className="w-12 text-[9px] ml-4">Low</span>
          <input
            value={config.low}
            onChange={(e) =>
              setConfig({ ...config, low: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

        {/* Other Parameters */}
        <p className="text-gray-300 text-[10px] mb-0 ml-2">
          Other Parameters
        </p>

        <div className="flex items-center gap-2 mb-1 ml-4">
          <span className="w-12 text-[9px]">Qnty</span>
          <input
            value={config.qnty}
            onChange={(e) =>
              setConfig({ ...config, qnty: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

        <div className="flex items-center gap-2 mb-1 ml-4">
          <span className="w-12 text-[9px]">Exc</span>
          <input
            value={config.exc}
            onChange={(e) =>
              setConfig({ ...config, exc: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

        <div className="flex items-center gap-2 mb-1 ml-4">
          <span className="w-12 text-[9px]">Curr</span>
          <input
            value={config.curr}
            onChange={(e) =>
              setConfig({ ...config, curr: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

        <div className="flex items-center gap-2 ml-4">
          <span className="w-12 text-[9px]">Gap</span>
          <input
            value={config.gap}
            onChange={(e) =>
              setConfig({ ...config, gap: e.target.value })
            }
            className="bg-gray-300 text-black rounded px-2 py-1 w-full text-[9px]"
          />
        </div>

      </div>


      {/* RIGHT PANEL */}
      <div className="flex-1 flex flex-col justify-between ">

        <pre className="text-[14px] font-mono leading-4 text-purple-300">
          {JSON.stringify(jsonPreview, null, 2)}
        </pre>

        <div className="flex justify-end mt-4">
          <button className="bg-[#00ad09] hover:bg-green-600 text-black font-semibold px-3 py-1 rounded text-[14px]">
            Update Config
          </button>
        </div>

      </div>

    </div>
  );
}
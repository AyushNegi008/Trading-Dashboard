export default function BotProfile() {
  return (
    <div className="bg-[#3b4256] rounded-xl p-3 py-2 min-w-[220px] text-white">

      {/* Title */}
      <h2 className="text-[11px] font-semibold mb-1">
        Bot Profile
      </h2>

      {/* Profit / Loss */}
      <div className="mb-1">
        <p className="text-gray-300 text-[11px] mb-0 ml-2">
          Profit / Loss
        </p>

        <div className="bg-[#50566e] rounded-md px-2  py-0.5 w-fit ml-2">
          <p className="text-[11px] text-gray-300">Profit</p>
          <p className="text-[#00ad09] text-default font-bold mr-3">
            $12.30
          </p>
        </div>
      </div>

      {/* Inventory */}
      <div className="mb-4">
        <p className="text-gray-300 text-[11px] mb-0 ml-2">
          Inventory
        </p>

        <div className="flex gap-4 ml-2">

          {/* Quantity */}
          <div className="bg-[#50566e] rounded-md px-2 py-0.5">
            <p className="text-[11px] text-gray-300">
              Quantity
            </p>
            <p className="text-default font-semibold">
              123
            </p>
          </div>

          {/* Value */}
          <div className="bg-[#50566e] rounded-md px-2 py-0.5">
            <p className="text-[11px] text-gray-300">
              Value
            </p>
            <p className="text-default font-semibold">
              $1586.7
            </p>
          </div>

        </div>
      </div>

      {/* Button */}
      <button className="w-full bg-[#00ad09] hover:bg-green-600 text-black font-semibold py-2 rounded-lg transition text-[14px]">
        View In IBKR
      </button>

    </div>
  );
}
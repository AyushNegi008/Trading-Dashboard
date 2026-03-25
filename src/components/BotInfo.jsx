import { Pencil } from "lucide-react";

import { useEffect, useState } from "react";

export default function BotInfo({session}) {

  // useEffect(() => {
  //     if (!session) return;
  //     fetch(`http://localhost:5000/api/bot/sessions`)
  //       .then(res => res.json())
  //       .then(data => setTrades(data));
  //   }, [session]);
  const daysMap = [
    { label: "M", value: "Mon" },
    { label: "T", value: "Tue" },
    { label: "W", value: "Wed" },
    { label: "T", value: "Thu" },
    { label: "F", value: "Fri" },
    { label: "S", value: "Sat" },
    { label: "S", value: "Sun" },
  ];

  return (
    <div className="bg-[#393e52] text-white p-3 rounded-lg  w-auto">

      {/* Title */}
      <h2 className="text-sm font-semibold mb-2">
        Bot Information
      </h2>

      {/* Top Info Boxes */}
      <div className="flex flex-gap-1px mb-2">

        <div className="bg-[#4a526a] rounded-md p-1 mr-1 pr-3">
          <p className="text-[11px] text-gray-300">Stock</p>
          <p className="text-sm ">{session?(session.symbol):"-"}</p>
        </div>

        <div className="bg-[#4a526a] rounded-md p-1 mr-1 pr-3">
          <p className="text-[11px] text-gray-300">Exchange</p>
          <p className="text-sm ">{session?(session.settings.exchange):"-"}</p>
        </div>
        <div className="bg-[#4a526a] rounded-md p-1 mr-1 pr-3">
          <p className="text-[11px] text-gray-300">Currency</p>
          <p className="text-sm ">{session?(session.settings.currency):"-"}</p>
        </div>

        <div className="bg-[#4a526a] rounded-md p-1 mr-1 pr-3">
          <p className="text-[11px] text-gray-300">Qnty</p>
          <p className="text-sm ">123</p>
        </div>

      </div>

      {/* Running Since */}
      <div className="mb-1">
        <p className="text-[11px] text-gray-300">
          Running Since
        </p>
        <p className="text-[#00ad09] text-de ">
          6h 43m 23s
        </p>
      </div>

      {/* Schedule */}
      <div>

        <p className="text-[11px] text-gray-300 mb-1">
          Schedule
        </p>

        <div className="flex gap-3 mb-2">

          <div className="bg-[#4a526a] rounded-md px-2 py-1 flex items-center gap-2">
            <div>
              <p className="text-xs text-gray-300">From</p>
              <p className="text-sm font-semibold">{session?(session.schedule.startTime):"-"}</p>
            </div>
            <Pencil size={14} className="text-gray-300" />
          </div>

          <div className="bg-[#4a526a] rounded-md px-2 py-1 flex items-center gap-2">
            <div>
              <p className="text-xs text-gray-300">To</p>
              <p className="text-sm font-semibold">{session?(session.schedule.endTime):"-"}</p>
            </div>
            <Pencil size={14} className="text-gray-300" />
          </div>

        </div>

        {/* Weekdays */}
        <div className="flex gap-2">
          {daysMap.map((day, index) => {
            const isActive = session?.schedule?.days?.includes(day.value);

            return (
              <span
                key={index}
                className={`text-[10px] px-1.5 py-0.5 rounded ${
                  isActive
                    ? "bg-[#00ad09] text-black"
                    : "bg-gray-500 text-white"
                }`}
              >
                {day.label}
              </span>
            );
          })}
        </div>
        

      </div>

    </div>
  );
}
import { Camera } from "lucide-react";
import { useEffect, useState } from "react";

export default function ActivityLogs({session}) {

  const [logs, setLogs] = useState([]);
  const [selectedLog, setSelectedLog] = useState(null);

  // ✅ Fetch logs
  useEffect(() => {
    if (!session) return;

    const fetchLogs = async () => {
      try {
        
        const cleanSession = session.id.replace("session_", "");
        const res = await fetch(`http://130.107.49.231:5000/api/logs/${cleanSession}`);
        const data = await res.json();
        setLogs(data);
        if (data.length > 0) setSelectedLog(data[0]);
      } catch (err) {
        console.error("Error fetching logs:", err);
      }
    };

    fetchLogs();

    // 🔁 Auto refresh every 2 sec
    const interval = setInterval(fetchLogs, 10000);
    return () => clearInterval(interval);
  }, [session]);

  return (
    <div className="bg-[#3e465b] text-white rounded-xl pt-4 w-[260px] h-[calc(100%-220px)] overflow-hidden relative flex flex-col justify-between">
      <div className="p-5 pt-0 pb-0 h-[calc(100%-182px)]">
        {/* Header */}
        <div className="flex justify-between items-center mb-2">
          <h2 className="font-semibold text-sm">Activity Logs</h2>

          <button className="bg-red-500 hover:bg-red-600 text-xs px-3 py-1 rounded">
            Clear logs
          </button>
        </div>

        {/* Logs */}
        <div className="space-y-3 overflow-auto overflow-y-scroll [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none] h-[calc(100%-32px)]">

          {logs.map((log) => (
            <div
              key={log._id}
              onClick={() => setSelectedLog(log)}
              className="flex gap-3 items-start cursor-pointer hover:bg-[#2f3545] p-1 rounded"
            >

              {/* Icon */}
              <div className="bg-pink-400 rounded-full p-2">
                <Camera size={14} className="text-black" />
              </div>

              {/* Text */}
              <div className="flex-1 text-[9px] text-gray-200 leading-relaxed">
                {log.message}
              </div>

              {/* Status */}
              <span
                className={`text-[9px] px-2 py-0.5 rounded ${
                  log.type === "BUY"
                    ? "bg-[#00ad09] text-black"
                    : log.type === "SELL"
                    ? "bg-blue-400 text-black"
                    : log.type === "ERROR"
                    ? "bg-red-500 text-white"
                    : "bg-yellow-300 text-black"
                }`}
              >
                {log.type}
              </span>
            </div>
          ))}
        </div>
      </div>
      <div className="bg-[#555c6c] relative bottom-0 left-0 p-5 pt-3 pb-3">
        {/* Log ID */}
        <p className="text-[10px] text-gray-300 mb-2">
          log_id_1i324u23729384y2_23234k2j3
        </p>

        {/* Details */}
        <div className="text-[10px] space-y-0">

          <div className="flex justify-between">
            <span className="text-gray-300">Operation</span>
            <span className="text-green-400 font-semibold">Buy</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Quantity</span>
            <span>123</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Total Inventory</span>
            <span>1,382</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Purchase Price</span>
            <span>$12.60</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Timestamp</span>
            <span>12012026@231202</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Iterative Buy Count</span>
            <span>4</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Next Action</span>
            <span>$12.70</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Profit per share</span>
            <span className="text-green-400">$0.10</span>
          </div>

          <div className="flex justify-between">
            <span className="text-gray-300">Total calculated profit</span>
            <span className="text-green-400 font-semibold">$12.30</span>
          </div>
        </div>

      </div>

    </div>
  );
}
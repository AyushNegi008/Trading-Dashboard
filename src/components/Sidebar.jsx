import { useEffect, useState } from "react";
import candle from "../assets/candle.png";


export default function Sidebar({ logout, onSelectSession, selectedSession }) {

  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    symbol: "",
    currency: "USD",
    exchange: "",
    buy_quantity: "",
    time_gap: "",
    buy_range: "",
    sell_range: "",
    startDate: "",
    endDate: "",
    startTime: "",
    endTime: "",
    days: []
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const toggleDay = (day) => {
    const exists = formData.days.includes(day);

    setFormData({
      ...formData,
      days: exists
        ? formData.days.filter((d) => d !== day)
        : [...formData.days, day]
    });
  };

  const daysList = ["Mon", "Tue", "Wed", "Thu", "Fri"];



  const addSession = async () => {
    try {
      const payload = {
        symbol: formData.symbol,
        settings: {
          currency: formData.currency,
          exchange: formData.exchange,
          buy_quantity: Number(formData.buy_quantity),
          time_gap: Number(formData.time_gap),
          buy_range: Number(formData.buy_range),
          sell_range: Number(formData.sell_range)
        },
        schedule: {
          startDate: formData.startDate,
          endDate: formData.endDate,
          startTime: formData.startTime,
          endTime: formData.endTime,
          days: formData.days
        }
      };

      await fetch("http://130.107.49.231:5000/api/bot/start", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
      });

      setShowModal(false);

      setFormData({
        symbol: "",
        currency: "USD",
        exchange: "",
        buy_quantity: "",
        time_gap: "",
        buy_range: "",
        sell_range: "",
        startDate: "",
        endDate: "",
        startTime: "",
        endTime: "",
        days: []
      });

      loadSessions();
    } catch (err) {
      console.error(err);
    }
  };


  // const sessions = new Array(8).fill("TSLA / NASDAQ");
  const [sessions, setSessions] = useState([]);


  const loadSessions = async () => {
    try {
      const res = await fetch("http://130.107.49.231:5000/api/bot/sessions");
      const data = await res.json();
      setSessions(data);
    } catch (err) {
      console.error(err);
    }
  };



  useEffect(() => {
    loadSessions();
  }, []);



  const deleteSession = async (sessionId) => {
  try {
    await fetch(`http://130.107.49.231:5000/api/bot/stop/${sessionId}`, {
      method: "POST",
      credentials: "include"
    });

    loadSessions(); // refresh list
  } catch (err) {
    console.error(err);
  }
};



  return (
    <div className="h-dvh bg-[#272d49] w-[15%] min-w-[230px] flex flex-col justify-between">
      <div className=" bg-[#272d49] p-4">
        <div className="flex gap-1">
          <img src={candle} className="h-[16px] w-[20px] invert"></img>
          <h2 className="text-sm font-bold mb-0">Trading Bots</h2>
        </div>
        <li className="text-xs font-bold mb-2 ml-4 text-[#00ad09]">Backend online</li>
        <hr className="border-1 border-gray-700 w-[15%] absolute left-0 "></hr>
        <div className="space-y-2 mt-6">
          <div className="flex gap-3">
            <h2 className="text-xs font-bold mb-1 underline text-[#00ad09]">LIVE</h2>
            <h2 className="text-xs font-bold mb-1">SLEEP</h2>
          </div>
          {sessions.map((s) => (
            <div
              key={s.id}
              onClick={() => onSelectSession(s)}
              className={`p-2 text-[11px] flex justify-between rounded cursor-pointer ${
                selectedSession?.id === s.id
                  ? "bg-[#00ad09]"
                  : "bg-[#2f3652]"
              }`}
            >
              <li className="ml-4">
                {s.symbol} / {s.settings.exchange}
              </li>

              <button
                onClick={(e) => {
                  e.stopPropagation();
                  deleteSession(s.id);
                }}
                className="text-white text-[11px] hover:text-red-600"
              >
                🗑
              </button>
            </div>
          ))}
        </div>

        <button 
          onClick={() => setShowModal(true)}
          className="mt-4 text-[11px] border border-dashed w-full p-2"
        >
          + Add Session
        </button>
      </div>

      <button
          onClick={logout}
          className="bg-red-500 p-2 rounded-lg bottom-0 relative m-4"
        >
        Logout
      </button>




      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-[#2f3652] p-5 rounded-lg w-[360px] space-y-3">

            <h2 className="text-sm font-bold">Create Trading Session</h2>

            {/* SYMBOL + EXCHANGE */}
            <div className="grid grid-cols-2 gap-2">
              <input
                name="symbol"
                placeholder="Symbol"
                value={formData.symbol}
                onChange={handleChange}
                className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded"
              />
              <input
                name="exchange"
                placeholder="Exchange"
                value={formData.exchange}
                onChange={handleChange}
                className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded"
              />
            </div>

            {/* SETTINGS */}
            <div className="grid grid-cols-2 gap-2">
              <input name="buy_quantity" placeholder="Buy Qty" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
              <input name="time_gap" placeholder="Time Gap" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
              <input name="buy_range" placeholder="Buy Range" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
              <input name="sell_range" placeholder="Sell Range" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
            </div>

            {/* DATE */}
            <div className="grid grid-cols-2 gap-2">
              <input type="date" name="startDate" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
              <input type="date" name="endDate" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
            </div>

            {/* TIME */}
            <div className="grid grid-cols-2 gap-2">
              <input type="time" name="startTime" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
              <input type="time" name="endTime" onChange={handleChange} className="w-full p-2 text-xs bg-[#272d49] border border-gray-600 rounded" />
            </div>

            {/* DAYS */}
            <div>
              <p className="text-[10px] text-gray-400 mb-1">Active Days</p>
              <div className="flex gap-1 flex-wrap">
                {daysList.map((day) => (
                  <button
                    key={day}
                    onClick={() => toggleDay(day)}
                    className={`px-2 py-1 text-xs rounded ${
                      formData.days.includes(day)
                        ? "bg-[#00ad09]"
                        : "bg-[#272d49]"
                    }`}
                  >
                    {day}
                  </button>
                ))}
              </div>
            </div>

            {/* ACTIONS */}
            <div className="flex justify-between mt-3">
              <button
                onClick={() => setShowModal(false)}
                className="text-xs px-3 py-1 bg-gray-500 rounded"
              >
                Cancel
              </button>

              <button
                onClick={addSession}
                className="text-xs px-3 py-1 bg-[#00ad09] rounded"
              >
                Start Bot
              </button>
            </div>
          </div>

          
        </div>
      )}
    </div>
  );
}
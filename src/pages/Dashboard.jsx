import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api/axios";

import Sidebar from "../components/Sidebar";
import BotInfo from "../components/BotInfo";
import ActivityLogs from "../components/ActivityLogs";
import TradingTable from "../components/TradingTable";

export default function Dashboard() {
  const [selectedSession, setSelectedSession] = useState(null);
  const navigate = useNavigate();

  // Check authentication
  useEffect(() => {
    const verifyUser = async () => {
      try {
        await API.get("/auth/verify");
      } catch (error) {
        navigate("/login");
      }
    };
    verifyUser();
  }, []);


  const logout = async () => {
    await API.post("/auth/logout");
    navigate("/login");
  };


  return (
    <div className="flex h-dvh absolute overflow-hidden w-[100%] text-white">

      {/* Sidebar */}
      <Sidebar 
        logout={logout} 
        onSelectSession={setSelectedSession}
        selectedSession={selectedSession}
      />

      {/* Main Area */}
      <div className="flex-1 flex flex-col h-dvh p-4 gap-4 gap-y-[1%] relative">

        <div className="flex justify-between pl-5 h-[4%] ">
            <li className="text-[#00ad09]">
              {selectedSession?.id || "No session selected"}
            </li>
            <div className="flex">
              <button className="bg-[#f3ff4e] p-2 py-0 rounded-md mr-4 text-black text-sm">Pause</button>
              <button className="bg-[#fd4545] p-2 py-0 rounded-md text-sm">Delete</button>
            </div>
        </div>
        {/* Top Section */}
        <div className="flex gap-6 relative h-[95%] flex-row">
          

          <div className="w-fit flex flex-col gap-4  relative h-full">
            <BotInfo session={selectedSession} />
            <ActivityLogs session={selectedSession} />
          </div>

          <div className="flex-1 h-full relative w-full">
            <TradingTable session={selectedSession} />
          </div>

        </div>

      </div>

    </div>
  );
}
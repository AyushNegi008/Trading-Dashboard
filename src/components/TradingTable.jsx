import BotProfile from "../components/BotProfile";
import Parameters from "../components/Parameters";

import { useEffect, useState } from "react";


export default function TradingTable({session}) {
  // const stocks = [
  //   { name: "TSLA", change: "+5.03%", price: 173.19 },
  //   { name: "COIN", change: "+6.70%", price: 257.04 },
  //   { name: "GOOGL", change: "+1.51%", price: 154.80 },
  // ];

  // const [Trade,setTrades] = useState([])

  // useEffect(() => {
  //   if (!session) return;
  //   fetch(`http://localhost:5000/api/bot/sessions`)
  //     .then(res => res.json())
  //     .then(data => setTrades(data));
  // }, [session]);

  return (
    <div className="  rounded-lg h-full w-full flex-1 relative overflow-hidden">
      <div className="bg-slate-800 h-[calc(100%-232px)] mb-[15px] rounded-lg  relative">

        {/* <h3 className="mb-3">Market Data</h3>

        <table className="w-full text-sm">

            <thead className="text-gray-400">
            <tr>
                <th className="text-left">Stock</th>
                <th>Change</th>
                <th>Price</th>
            </tr>
            </thead>

            <tbody>
            {stocks.map((s, i) => (
                <tr key={i} className="border-t border-slate-700">
                <td>{s.name}</td>
                <td className="text-green-400">{s.change}</td>
                <td>${s.price}</td>
                </tr>
            ))}
            </tbody>

        </table> */}
        <iframe src="http://130.107.49.231:32768/guacamole" className="w-full h-full"></iframe>

      </div>



      {/* Bottom Section */}
        <div className="flex gap-4 relative bottom-0 left-0 w-full">
            <BotProfile session={session}/>
            <Parameters session={session}/>
        </div>

    </div>
  );
}
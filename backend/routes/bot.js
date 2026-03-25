const express = require("express");
const router = express.Router();
const fs = require("fs");
const FILE = "sessions.json";

const { startBot, stopBot, getSessions } = require("../services/botManager");


// ✅ START BOT + SAVE FULL DATA
router.post("/start", (req, res) => {
  try {
    const { symbol, settings, schedule } = req.body;

    if (
      !symbol ||
      !settings?.exchange ||
      !settings?.buy_quantity ||
      !schedule?.startTime ||
      !schedule?.endTime
    ) {
      return res.status(400).json({ message: "Invalid input" });
    }

    const sessionId = "session_" + Date.now();

    // ✅ Read existing file
    let fileSessions = [];
    if (fs.existsSync(FILE)) {
      fileSessions = JSON.parse(fs.readFileSync(FILE, "utf-8"));
    }

    // ✅ Create new session
    const newSession = {
      id: sessionId,
      symbol,
      settings,
      schedule
    };

    // ✅ Save to file
    fileSessions.push(newSession);
    fs.writeFileSync(FILE, JSON.stringify(fileSessions, null, 2));

    // ✅ Start bot
    startBot(sessionId, {
      symbol,
      settings,
      schedule
    });

    res.json({
      message: "Trading session started",
      sessionId
    });

  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Server error" });
  }
});


// ✅ STOP BOT + REMOVE FROM FILE
router.post("/stop/:id", (req, res) => {
  const sessionId = req.params.id;

  const stopped = stopBot(sessionId);

  if (!stopped) {
    return res.status(404).json({ message: "Session not found" });
  }

  // ✅ Remove from file
  if (fs.existsSync(FILE)) {
    let fileSessions = JSON.parse(fs.readFileSync(FILE, "utf-8"));
    fileSessions = fileSessions.filter((s) => s.id !== sessionId);
    fs.writeFileSync(FILE, JSON.stringify(fileSessions, null, 2));
  }

  res.json({ message: "Session stopped & removed" });
});


router.get("/sessions", (req, res) => {
  try {
    let fileSessions = [];

    if (fs.existsSync(FILE)) {
      fileSessions = JSON.parse(fs.readFileSync(FILE, "utf-8"));
    }

    const runningSessions = getSessions();

    // ✅ FULL MERGE
    const merged = fileSessions.map((s) => {
      const running = runningSessions.find(r => r.id === s.id);

      return {
        ...s, // ✅ full file data (symbol, settings, schedule, etc.)

        status: running ? "running" : "stopped",

        // ✅ runtime data (if available)
        runtime: running || null
      };
    });

    // ✅ Include sessions running but NOT in file (edge case)
    const extraRunning = runningSessions.filter(
      r => !fileSessions.find(s => s.id === r.id)
    );

    const finalData = [...merged, ...extraRunning];

    res.json(finalData);

  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Error reading sessions" });
  }
});


module.exports = router;
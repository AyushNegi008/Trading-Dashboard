const { spawn } = require("child_process");
const fs = require("fs");

const FILE = "sessions.json";

// ✅ Runtime sessions (only running bots)
const sessions = {};


// ✅ RESTORE FROM FILE ON SERVER START
function restoreSessions() {
  if (!fs.existsSync(FILE)) return;

  const savedSessions = JSON.parse(fs.readFileSync(FILE, "utf-8"));

  savedSessions.forEach((s) => {
    console.log("🔄 Restoring session:", s.id);

    startBot(s.id, {
      symbol: s.symbol,
      settings: s.settings,
      schedule: s.schedule
    });
  });
}


// ✅ START BOT
function startBot(sessionId, config) {
  const bot = spawn("venv/bin/python", [
    "bot.py",
    sessionId,
    config.symbol,
    JSON.stringify(config.settings),
    JSON.stringify(config.schedule)
  ]);

  sessions[sessionId] = {
    process: bot,
    config,
    status: "running"
  };

  bot.stdout.on("data", (data) => {
    console.log(`[BOT ${sessionId}] ${data}`);
  });

  bot.stderr.on("data", (data) => {
    console.error(`[BOT ERROR ${sessionId}] ${data}`);
  });

  bot.on("close", (code) => {
    console.log(`❌ Bot ${sessionId} stopped with code ${code}`);

    if (sessions[sessionId]) {
      sessions[sessionId].status = "stopped";
      delete sessions[sessionId];
    }
  });

  return sessionId;
}


// ✅ STOP BOT
function stopBot(sessionId) {
  if (sessions[sessionId]) {
    sessions[sessionId].process.kill();
    delete sessions[sessionId];
    return true;
  }
  return false;
}


// ✅ GET ONLY RUNNING SESSIONS
function getSessions() {
  return Object.entries(sessions).map(([id, value]) => ({
    id,
    symbol: value.config.symbol,
    exchange: value.config.settings?.exchange,
    status: value.status
  }));
}


module.exports = {
  startBot,
  stopBot,
  getSessions,
  restoreSessions
};
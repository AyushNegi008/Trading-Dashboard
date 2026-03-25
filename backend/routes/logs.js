const express = require("express");
const router = express.Router();
const { MongoClient } = require("mongodb");

const MONGO_URI = process.env.MONGO_URI;

let db;

async function connectDB() {
  if (!db) {
    const client = new MongoClient(MONGO_URI);
    await client.connect();
    db = client.db("trading");
  }
  return db;
}

// ✅ GET logs by session
router.get("/:sessionId", async (req, res) => {
  try {
    const db = await connectDB();

    const logs = await db
      .collection("bot_logs")
      .find({ sessionId: req.params.sessionId })
      .sort({ timestamp: -1 })
      .limit(50)
      .toArray();

    res.json(logs);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;
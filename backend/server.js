require("dotenv").config();

const { restoreSessions } = require("./services/botManager");

const express = require("express");
const cors = require("cors");
const cookieParser = require("cookie-parser");
const helmet = require("helmet");
const rateLimit = require("express-rate-limit");

const connectDB = require("./config/db");
const authRoutes = require("./routes/auth");

const botRoutes = require("./routes/bot");

const logRoutes = require("./routes/logs");

const app = express();

connectDB();

app.use(express.json());
app.use(cookieParser());
app.use(helmet());

app.use(cors({
  origin: "http://localhost:5173",
  credentials: true
}));

const limiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100
});

app.use(limiter);

app.use("/api/auth", authRoutes);

app.use("/api/bot", botRoutes);

app.use("/api/logs", logRoutes);


app.listen(process.env.PORT, () => {
  console.log("Server running on port ",process.env.PORT);

  restoreSessions();
});
const express = require("express");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");

const User = require("../models/User");
const verifyJWT = require("../middleware/authMiddleware");

const { generateAccessToken, generateRefreshToken } = require("../utils/generateTokens");

const router = express.Router();


// REGISTER
router.post("/register", async (req, res) => {
  try {
    const { username, email, password } = req.body;
    // 🔍 Check existing user
    const existingUser = await User.findOne({
      $or: [{ email }, { username }]
    });
    if (existingUser) {
      return res.status(400).json({
        message: "User already exists"
      });
    }
    // 🔐 Hash password
    const hashedPassword = await bcrypt.hash(password, 12);
    // 👤 Create user
    await User.create({
      username,
      email,
      password: hashedPassword
    });
    res.status(201).json({
      message: "User created successfully"
    });
  } catch (err) {
    res.status(500).json({
      error: err.message
    });
  }
});

// LOGIN
router.post("/login", async (req, res) => {

  const { email, password } = req.body;

  const user = await User.findOne({ email });

  if (!user) return res.status(401).json({ message: "Invalid credentials" });

  const valid = await bcrypt.compare(password, user.password);

  if (!valid) return res.status(401).json({ message: "Invalid credentials" });

  const verified = await user.verified;

  if (!verified) return res.status(401).json({ message: "User not verified" });;

  const accessToken = generateAccessToken(user._id);
  const refreshToken = generateRefreshToken(user._id);

  user.refreshToken = refreshToken;
  await user.save();

  res.cookie("accessToken", accessToken, {
    httpOnly: true,
    secure: false, // set true in production (HTTPS)
    sameSite: "Strict",
    maxAge: 7 * 24 * 60 * 60 * 1000
  });

  res.cookie("refreshToken", refreshToken, {
    httpOnly: true,
    secure: false,
    sameSite: "Strict",
    maxAge: 7 * 24 * 60 * 60 * 1000
  });

  res.json({ message: "Login successful" });

});


// VERIFY USER (used by dashboard)
router.get("/verify", verifyJWT, async (req, res) => {

  const user = await User.findById(req.user).select("-password");

  res.json({
    authenticated: true,
    user
  });

});


// REFRESH TOKEN
router.post("/refresh", async (req, res) => {

  const refreshToken = req.cookies.refreshToken;

  if (!refreshToken) return res.sendStatus(401);

  const decoded = jwt.verify(refreshToken, process.env.JWT_REFRESH_SECRET);

  const accessToken = generateAccessToken(decoded.userId);

  res.cookie("accessToken", accessToken, {
    httpOnly: true,
    secure: false,
    sameSite: "Strict"
  });

  res.json({ message: "Token refreshed" });
});


// LOGOUT
router.post("/logout", async (req, res) => {

  res.clearCookie("accessToken");
  res.clearCookie("refreshToken");

  res.json({ message: "Logged out" });

});

module.exports = router;
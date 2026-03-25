import axios from "axios";

const API = axios.create({
  baseURL: "http://130.107.49.231:5000/api",
  withCredentials: true
});

export default API;
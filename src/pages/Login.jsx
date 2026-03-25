import { useState } from "react";
import API from "../api/axios";
import { useNavigate } from "react-router-dom";

export default function Login() {

  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: ""
  });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {

      await API.post("/auth/login", form);

      navigate("/");

    } catch (err) {
      alert("Login failed");
    }
  };

  return (
    <div className="w-full h-dvh justify-center flex items-center align-middle ">
        <div style={{padding:"40px"}} className="flex1 justify-center center w-fit h-fit bg-[#272d49] rounded-lg">

        <h2 className="text-[white] font-semibold mb-3">Login</h2>
           

        <form  className="w-[270px]" onSubmit={handleSubmit}>

            <input className="bg-[#3d3d62] w-full mb-4 rounded-lg p-[8px] text-[white]"
            type="email"
            name="email"
            placeholder="Email"
            onChange={handleChange}
            />

            <br/>

            <input className="bg-[#3d3d62] w-full mb-4 rounded-lg p-[8px] text-[white]"
            type="password"
            name="password"
            placeholder="Password"
            onChange={handleChange}
            />

            <br/>

            <button  className="bg-[green] p-2 rounded-lg w-full text-[white] font-semibold" type="submit">Login</button>

        </form>

        </div>
    </div>
  );
}
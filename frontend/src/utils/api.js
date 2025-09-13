import axios from "axios";
const API = axios.create({ baseURL: "http://localhost:8000" });

export function setAuth(token){
  API.defaults.headers.common["Authorization"] = `Bearer ${token}`;
}

export default API;

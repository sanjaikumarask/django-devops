import axios from "axios";

export async function vendorLogin(email, password) {
  const res = await axios.post("/api/auth/vendor/login/", {
    email,
    password,
  });

  const { access, refresh } = res.data;

  if (!access || !refresh) {
    throw new Error("Invalid login response");
  }

  localStorage.setItem("vendor_access_token", access);
  localStorage.setItem("vendor_refresh_token", refresh);

  return res.data;
}

export function vendorLogout() {
  localStorage.removeItem("vendor_access_token");
  localStorage.removeItem("vendor_refresh_token");
}

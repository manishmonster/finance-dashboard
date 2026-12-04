import { Outlet } from "react-router-dom";
import { useAuth } from "../auth.jsx";

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <>
      <header className="app-header">
        <div className="container">
          <span className="brand">Finance Dashboard</span>
          <div className="header-right">
            <span className="muted">{user.email}</span>
            <button onClick={logout}>Log out</button>
          </div>
        </div>
      </header>
      <main className="container">
        <Outlet />
      </main>
    </>
  );
}

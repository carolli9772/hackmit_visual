import React from "react";
import { Link } from "react-router-dom";

export default function Sidebar({ open, onClose, onLogout }) {
  // `open` (bool) controls visibility
  // `onClose` is called when user clicks outside or the X button
  // `onLogout` is called when user clicks Logout

  // keyboard accessibility
  const handleKeyClose = (e) => {
    if (e.key === "Escape") onClose?.();
  };

  React.useEffect(() => {
    if (open) {
      document.addEventListener("keydown", handleKeyClose);
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
      document.removeEventListener("keydown", handleKeyClose);
    }
    return () => {
      document.body.style.overflow = "";
      document.removeEventListener("keydown", handleKeyClose);
    };
  }, [open]);

  return (
    <div
      aria-hidden={!open}
      className={`fixed inset-0 z-40 transition-opacity ${open ? "opacity-100 pointer-events-auto" : "opacity-0 pointer-events-none"}`}
      onClick={onClose}
    >
      <div className={`absolute inset-0 bg-black/50`} />

      <aside
        role="dialog"
        aria-label="Main menu"
        onClick={(e) => e.stopPropagation()}
        className={`fixed left-0 top-0 bottom-0 z-50 w-72 max-w-full bg-white shadow-2xl transform transition-transform
                    ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex items-center justify-between px-4 py-4 border-b">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-md bg-gradient-to-br from-indigo-600 to-pink-500 flex items-center justify-center text-white font-bold">
              SS
            </div>
            <div className="text-lg font-semibold">SynestheSite</div>
          </div>
          <button
            onClick={onClose}
            aria-label="Close menu"
            className="p-2 rounded hover:bg-slate-100"
          >
            ✕
          </button>
        </div>

        <nav className="px-2 py-4">
          <ul className="flex flex-col gap-1">
            <li>
              <Link
                to="/profile"
                onClick={onClose}
                className="block px-4 py-3 rounded hover:bg-slate-50"
              >
                Profile
              </Link>
            </li>

            <li>
              <Link
                to="/social"
                onClick={onClose}
                className="block px-4 py-3 rounded hover:bg-slate-50"
              >
                Social
              </Link>
            </li>

            <li>
              <Link
                to="/settings"
                onClick={onClose}
                className="block px-4 py-3 rounded hover:bg-slate-50"
              >
                Settings
              </Link>
            </li>

            <li>
              <button
                onClick={() => { onClose?.(); onLogout?.(); }}
                className="w-full text-left px-4 py-3 rounded hover:bg-slate-50"
              >
                Logout
              </button>
            </li>
          </ul>
        </nav>

        <div className="mt-auto px-4 py-6 border-t text-sm text-gray-500">
          <div>Made with ❤️ for the hackathon</div>
        </div>
      </aside>
    </div>
  );
}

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
        <div className="flex items-center justify-between px-6 py-6 border-b border-sage/20">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-sage to-peach flex items-center justify-center text-white font-light">
              ♪
            </div>
            <div className="text-lg font-medium text-gray-800 tracking-wide">Synesthetix</div>
          </div>
          <button
            onClick={onClose}
            aria-label="Close menu"
            className="p-2 rounded-full hover:bg-sage/10 text-gray-700 transition-colors"
          >
            ✕
          </button>
        </div>

        <nav className="px-4 py-6">
          <ul className="flex flex-col gap-2">
            <li>
              <Link
                to="/profile"
                onClick={onClose}
                className="block px-6 py-3 rounded-full hover:bg-sage/10 text-gray-600 hover:text-gray-800 transition-all font-medium"
              >
                Profile
              </Link>
            </li>

            {/* <li>
              <Link
                to="/social"
                onClick={onClose}
                className="block px-6 py-3 rounded-full hover:bg-peach/10 text-gray-600 hover:text-gray-800 transition-all font-medium"
              >
                Social
              </Link>
            </li>

            <li>
              <Link
                to="/settings"
                onClick={onClose}
                className="block px-6 py-3 rounded-full hover:bg-cream/20 text-gray-600 hover:text-gray-800 transition-all font-medium"
              >
                Settings
              </Link>
            </li> */}

            <li>
              <button
                onClick={() => { onClose?.(); onLogout?.(); }}
                className="w-full text-left px-6 py-3 rounded-full hover:bg-rose/10 text-gray-600 hover:text-rose transition-all font-medium"
              >
                Logout
              </button>
            </li>
          </ul>
        </nav>

        <div className="mt-auto px-6 py-6 border-t border-sage/20 text-sm text-gray-500">
          <div className="font-medium tracking-wide">Made with ♪ for the hackathon</div>
        </div>
      </aside>
    </div>
  );
}

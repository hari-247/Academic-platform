import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";

type Role = "staff" | "student";

interface User {
  id: string;
  name: string;
  username: string;
  role: Role;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  setPortalType: (type: Role) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | null>(null);

// Default credentials for direct portal access
const DEFAULT_USERS: Record<Role, User> = {
  staff: {
    id: "staff_001",
    name: "Dr. Ramesh Kumar",
    username: "staff_demo",
    role: "staff",
  },
  student: {
    id: "stu_001",
    name: "Arjun Sharma",
    username: "student_demo",
    role: "student",
  },
};

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);

  // Check for saved portal type on mount
  useEffect(() => {
    const savedPortalType = localStorage.getItem("portalType") as Role | null;
    if (savedPortalType && (savedPortalType === "staff" || savedPortalType === "student")) {
      setUser(DEFAULT_USERS[savedPortalType]);
    }
  }, []);

  const setPortalType = (type: Role) => {
    const defaultUser = DEFAULT_USERS[type];
    setUser(defaultUser);
    localStorage.setItem("portalType", type);
    console.log(`Portal type set to: ${type}`, defaultUser);
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem("portalType");
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, setPortalType, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
};

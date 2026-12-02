import React, { createContext, useContext, useState, useEffect } from 'react';
import { authApi } from '../api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem('user');
    return savedUser ? JSON.parse(savedUser) : null;
  });
  const [faculty, setFaculty] = useState(() => {
    const savedFaculty = localStorage.getItem('faculty');
    return savedFaculty ? JSON.parse(savedFaculty) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('token') || null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const verifyToken = async () => {
      if (token) {
        try {
          const res = await authApi.getCurrentUser();
          setUser(res.data.user);
          if (res.data.faculty) {
            setFaculty(res.data.faculty);
            localStorage.setItem('faculty', JSON.stringify(res.data.faculty));
          }
          localStorage.setItem('user', JSON.stringify(res.data.user));
        } catch (err) {
          logout();
        }
      }
      setLoading(false);
    };
    verifyToken();
  }, [token]);

  const login = (userData, facultyData, authToken) => {
    setUser(userData);
    setFaculty(facultyData);
    setToken(authToken);
    localStorage.setItem('user', JSON.stringify(userData));
    if (facultyData) {
      localStorage.setItem('faculty', JSON.stringify(facultyData));
    }
    localStorage.setItem('token', authToken);
  };

  const updateFacultyProfile = (newFacultyData) => {
    setFaculty(newFacultyData);
    localStorage.setItem('faculty', JSON.stringify(newFacultyData));
  };

  const logout = () => {
    setUser(null);
    setFaculty(null);
    setToken(null);
    localStorage.removeItem('user');
    localStorage.removeItem('faculty');
    localStorage.removeItem('token');
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        faculty,
        token,
        loading,
        login,
        logout,
        updateFacultyProfile,
        isAuthenticated: !!token && !!user,
        isFaculty: user?.role === 'FACULTY',
        isAdmin: user?.role === 'ADMIN' || user?.role === 'SUPER_ADMIN',
        isSuperAdmin: user?.role === 'SUPER_ADMIN',
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);

import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext();

// Custom hook to use auth context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Token storage utilities
const TOKEN_KEY = 'book_app_token';
const USER_KEY = 'book_app_user';

const tokenStorage = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  remove: () => localStorage.removeItem(TOKEN_KEY),
};

const userStorage = {
  get: () => {
    const user = localStorage.getItem(USER_KEY);
    return user ? JSON.parse(user) : null;
  },
  set: (user) => localStorage.setItem(USER_KEY, JSON.stringify(user)),
  remove: () => localStorage.removeItem(USER_KEY),
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Initialize auth state from localStorage
  useEffect(() => {
    const initializeAuth = () => {
      try {
        const storedToken = tokenStorage.get();
        const storedUser = userStorage.get();

        if (storedToken && storedUser) {
          setToken(storedToken);
          setUser(storedUser);
          // Set default axios header
          axios.defaults.headers.common['Authorization'] = `Bearer ${storedToken}`;
        }
      } catch (error) {
        console.error('Error initializing auth:', error);
        // Clear corrupted data
        logout();
      } finally {
        setLoading(false);
      }
    };

    initializeAuth();
  }, []);

  // Login function
  const login = async (credentials) => {
    try {
      setLoading(true);
      setError(null);

      const response = await axios.post('http://localhost:5000/auth/login', credentials);
      const { access_token, user: userData } = response.data;

      // Store token and user data
      tokenStorage.set(access_token);
      userStorage.set(userData);
      
      // Update state
      setToken(access_token);
      setUser(userData);
      
      // Set default axios header
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

      return { success: true };
    } catch (error) {
      const errorMessage = error.response?.data?.error || 'Login failed';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Register function
  const register = async (userData) => {
    try {
      setLoading(true);
      setError(null);

      const response = await axios.post('http://localhost:5000/auth/register', userData);
      
      // Auto-login after successful registration
      const loginResult = await login({
        username: userData.username,
        password: userData.password
      });

      return loginResult;
    } catch (error) {
      const errorMessage = error.response?.data?.error || 'Registration failed';
      const errorDetails = error.response?.data?.details || {};
      setError(errorMessage);
      return { 
        success: false, 
        error: errorMessage,
        details: errorDetails
      };
    } finally {
      setLoading(false);
    }
  };

  // Logout function
  const logout = () => {
    // Clear storage
    tokenStorage.remove();
    userStorage.remove();
    
    // Clear state
    setToken(null);
    setUser(null);
    setError(null);
    
    // Remove axios default header
    delete axios.defaults.headers.common['Authorization'];
  };

  // Check if user is authenticated
  const isAuthenticated = Boolean(token && user);

  // Verify token validity (optional - for token refresh)
  const verifyToken = async () => {
    if (!token) return false;

    try {
      await axios.get('http://localhost:5000/auth/me');
      return true;
    } catch (error) {
      if (error.response?.status === 401) {
        logout();
      }
      return false;
    }
  };

  const value = {
    user,
    token,
    loading,
    error,
    isAuthenticated,
    login,
    register,
    logout,
    verifyToken,
    setError, // For clearing errors
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
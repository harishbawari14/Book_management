import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import ProtectedRoute from './components/auth/ProtectedRoute';
import Navbar from './components/layout/Navbar';
import Login from './components/auth/Login';
import Register from './components/auth/Register';
import Books from './Books';
import CreateBook from './CreateBook'; 
import UpdateBook from './UpdateBook';
import SearchBook from './SearchBook';
import './styles/BookManager.css';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="min-vh-100 bg-light">
          <Navbar />
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            
            {/* Protected Routes */}
            <Route path="/" element={
              <ProtectedRoute>
                <Books />
              </ProtectedRoute>
            } />
            <Route path="/create" element={
              <ProtectedRoute>
                <CreateBook />
              </ProtectedRoute>
            } />
            <Route path="/search" element={
              <ProtectedRoute>
                <SearchBook />
              </ProtectedRoute>
            } />
            <Route path="/update" element={
              <ProtectedRoute>
                <UpdateBook />
              </ProtectedRoute>
            } />
          </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;

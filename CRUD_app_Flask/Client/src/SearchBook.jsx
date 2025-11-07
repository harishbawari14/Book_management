// src/components/SearchBook.jsx

import React, { useState } from 'react';
import axios from 'axios';

const SearchBook = () => {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      // Send GET request to Flask API
      const res = await axios.get(`http://localhost:5000/search`, {
        params: { keyword: keyword },
      });
      setResults(res.data); // Save books to state
    } catch (err) {
      console.error('Error fetching books:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mt-4">
      <h2>🔍 Search Books</h2>

      <form onSubmit={handleSearch} className="mb-3">
        <div className="input-group">
          <input
            type="text"
            className="form-control"
            placeholder="Enter book name or publisher"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">
            Search
          </button>
        </div>
      </form>

      {loading ? (
        <p>Loading...</p>
      ) : results.length === 0 && keyword ? (
        <p>No books found for "{keyword}".</p>
      ) : (
        <div>
          {results.map((book) => (
            <div key={book.id} className="card mb-2">
              <div className="card-body">
                <h5 className="card-title">{book.name}</h5>
                <p className="card-text">
                  <strong>Publisher:</strong> {book.publisher} <br />
                  <strong>Date:</strong> {book.date} <br />
                  <strong>Cost:</strong> {book.cost}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default SearchBook;

// InlineSearch.jsx - A simplified search input component for header use
import React, { useState } from 'react';
import './styles/Forms.css';

const InlineSearch = ({ onSearch, onClear, loading = false, placeholder = "Search books..." }) => {
  const [keyword, setKeyword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (keyword.trim()) {
      onSearch(keyword.trim());
    }
  };

  const handleClear = () => {
    setKeyword('');
    onClear();
  };

  const handleChange = (e) => {
    const value = e.target.value;
    setKeyword(value);
    
    // If input is cleared, trigger clear function
    if (value === '') {
      onClear();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="search-form">
      <div className="search-input-group">
        <input
          type="text"
          className="search-input"
          placeholder={placeholder}
          value={keyword}
          onChange={handleChange}
          disabled={loading}
        />
        {keyword && (
          <button 
            type="button" 
            className="clear-btn"
            onClick={handleClear}
            disabled={loading}
            title="Clear search"
          >
            <i className="bi bi-x"></i>
          </button>
        )}
        <button 
          type="submit" 
          className="search-btn"
          disabled={loading || !keyword.trim()}
          title="Search books"
        >
          {loading ? (
            <i className="bi bi-arrow-repeat"></i>
          ) : (
            <i className="bi bi-search"></i>
          )}
        </button>
      </div>
    </form>
  );
};

export default InlineSearch;
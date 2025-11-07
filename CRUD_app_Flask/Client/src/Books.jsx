// Books.js
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { booksAPI } from './services/api';
import { Link } from 'react-router-dom';
import InlineSearch from './InlineSearch';
import './HeaderLayout.css';
import './styles/BookManager.css';

const Books = () => {
    const [books, setBooks] = useState([]);
    const [searchResults, setSearchResults] = useState([]);
    const [searchKeyword, setSearchKeyword] = useState('');
    const [isSearchMode, setIsSearchMode] = useState(false);
    const [searchLoading, setSearchLoading] = useState(false);
    const navigate = useNavigate();

    const handleUpdate = (book) => {
        navigate('/update', { state: { book } });
    };

    const handleDelete = async (bookId) => {
        try {
            await booksAPI.delete(bookId);
            setBooks(books.filter(book => book.id !== bookId));
        } catch (err) {
            console.error('Error deleting book:', err);
        }
    };

    const handleSearch = async (keyword) => {
        setSearchLoading(true);
        setSearchKeyword(keyword);

        try {
            const res = await booksAPI.search(keyword);
            setSearchResults(res.data);
            setIsSearchMode(true);
        } catch (err) {
            console.error('Error fetching books:', err);
            // Keep previous state on error
        } finally {
            setSearchLoading(false);
        }
    };

    const clearSearch = () => {
        setSearchKeyword('');
        setSearchResults([]);
        setIsSearchMode(false);
        setSearchLoading(false);
    };

    useEffect(() => {
        const fetchBooks = async () => {
            try {
                const res = await booksAPI.getAll();
                if (Array.isArray(res.data)) {
                    setBooks(res.data);
                } else {
                    console.error('Expected an array but got:', res.data);
                }
            } catch (err) {
                console.error('Error fetching books:', err);
            }
        };

        fetchBooks();
    }, []);

    return (
        <div className='container main-container'>
            {/* Responsive Header Section */}
            <div className="header-section d-flex justify-content-between align-items-center flex-column flex-md-row">
                <div className="header-left">
                    <Link to='/create' className='btn btn-success'>
                        <i className="bi bi-plus-circle me-2"></i>
                        Add New Book
                    </Link>
                </div>
                <div className="header-right">
                    <InlineSearch
                        onSearch={handleSearch}
                        onClear={clearSearch}
                        loading={searchLoading}
                        placeholder="Search books..."
                    />
                </div>
            </div>

            {/* Display search results or regular books */}
            {isSearchMode ? (
                searchResults.length > 0 ? (
                    <div className="table-container">
                        <div className="search-results-header">
                            <i className="bi bi-search me-2"></i>
                            Search results for "{searchKeyword}" ({searchResults.length} found)
                        </div>
                        <table className="table">
                            <thead>
                                <tr>
                                    <th scope='col'>
                                        <i className="bi bi-building me-2"></i>
                                        Publisher
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-book me-2"></i>
                                        Book Title
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-calendar me-2"></i>
                                        Date
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-currency-dollar me-2"></i>
                                        Cost
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-gear me-2"></i>
                                        Actions
                                    </th>
                                </tr>
                            </thead>
                            <tbody>
                                {searchResults.map(book =>
                                    <tr key={book.id}>
                                        <td className="publisher-cell">{book.publisher}</td>
                                        <td className="book-name-cell">{book.name}</td>
                                        <td className="date-cell">{book.date}</td>
                                        <td className="cost-cell">{book.cost}</td>
                                        <td>
                                            <div className="action-buttons">
                                                <button 
                                                    className="btn btn-primary btn-sm" 
                                                    onClick={() => handleUpdate(book)}
                                                    title="Edit book"
                                                >
                                                    <i className="bi bi-pencil me-1"></i>
                                                    Update
                                                </button>
                                                <button 
                                                    className="btn btn-danger btn-sm" 
                                                    onClick={() => handleDelete(book.id)}
                                                    title="Delete book"
                                                >
                                                    <i className="bi bi-trash me-1"></i>
                                                    Delete
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                ) : (
                    <div className="no-search-results">
                        <i className="bi bi-search icon"></i>
                        <h4>No books found for "{searchKeyword}"</h4>
                        <p className="text-muted">Try searching with different keywords or check your spelling</p>
                        <button className="btn btn-outline-primary mt-2" onClick={clearSearch}>
                            <i className="bi bi-arrow-left me-2"></i>
                            Back to All Books
                        </button>
                    </div>
                )
            ) : (
                books.length !== 0 ? (
                    <div className="table-container">
                        <table className="table">
                            <thead>
                                <tr>
                                    <th scope='col'>
                                        <i className="bi bi-building me-2"></i>
                                        Publisher
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-book me-2"></i>
                                        Book Title
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-calendar me-2"></i>
                                        Date
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-currency-dollar me-2"></i>
                                        Cost
                                    </th>
                                    <th scope='col'>
                                        <i className="bi bi-gear me-2"></i>
                                        Actions
                                    </th>
                                </tr>
                            </thead>
                            <tbody>
                                {books.map(book =>
                                    <tr key={book.id}>
                                        <td className="publisher-cell">{book.publisher}</td>
                                        <td className="book-name-cell">{book.name}</td>
                                        <td className="date-cell">{book.date}</td>
                                        <td className="cost-cell">{book.cost}</td>
                                        <td>
                                            <div className="action-buttons">
                                                <button 
                                                    className="btn btn-primary btn-sm" 
                                                    onClick={() => handleUpdate(book)}
                                                    title="Edit book"
                                                >
                                                    <i className="bi bi-pencil me-1"></i>
                                                    Update
                                                </button>
                                                <button 
                                                    className="btn btn-danger btn-sm" 
                                                    onClick={() => handleDelete(book.id)}
                                                    title="Delete book"
                                                >
                                                    <i className="bi bi-trash me-1"></i>
                                                    Delete
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                ) : (
                    <div className="no-records">
                        <i className="bi bi-book icon"></i>
                        <h2>No Books Available</h2>
                        <p>Start building your library by adding your first book!</p>
                        <Link to='/create' className='btn btn-success btn-lg mt-3'>
                            <i className="bi bi-plus-circle me-2"></i>
                            Add Your First Book
                        </Link>
                    </div>
                )
            )}
        </div>
    );
}

export default Books;
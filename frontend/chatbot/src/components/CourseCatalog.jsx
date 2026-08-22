import React, { useState, useEffect } from 'react';
import { Search, BookOpen, User, Award, Layers, ChevronRight, Filter } from 'lucide-react';
import CourseDetailModal from './CourseDetailModal';
import { API_BASE_URL } from '../config';

const CourseCatalog = () => {
  const [courses, setCourses] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [selectedCourseCode, setSelectedCourseCode] = useState(null);

  useEffect(() => {
    fetch(`${API_BASE_URL}/courses`)
      .then((res) => res.json())
      .then((data) => {
        setCourses(data || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error('Error fetching courses:', err);
        setLoading(false);
      });
  }, []);

  const filteredCourses = courses.filter((c) => {
    const q = searchQuery.toLowerCase();
    return (
      c.code?.toLowerCase().includes(q) ||
      c.name?.toLowerCase().includes(q) ||
      c.instructor?.toLowerCase().includes(q) ||
      c.description?.toLowerCase().includes(q)
    );
  });

  return (
    <div className="catalog-container">
      {/* Header & Search */}
      <div className="catalog-header glass-panel">
        <div>
          <span className="catalog-badge">COURSE CATALOG</span>
          <h2 className="catalog-title">Explore Academic Syllabi</h2>
          <p className="catalog-subtitle">
            Search through officially indexed university course syllabi, instructor data, and prerequisites.
          </p>
        </div>

        <div className="search-box">
          <Search size={18} className="search-icon" />
          <input
            type="text"
            placeholder="Search by code, title, or instructor..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="search-input"
          />
          {searchQuery && (
            <button className="clear-search" onClick={() => setSearchQuery('')}>
              ✕
            </button>
          )}
        </div>
      </div>

      {/* Grid view */}
      {loading ? (
        <div className="catalog-loading">
          <div className="spinner"></div>
          <p>Loading course catalog...</p>
        </div>
      ) : filteredCourses.length === 0 ? (
        <div className="catalog-empty glass-panel">
          <BookOpen size={40} className="empty-icon" />
          <h3>No courses found</h3>
          <p>Try searching for a different keyword or course code.</p>
        </div>
      ) : (
        <div className="course-grid">
          {filteredCourses.map((item, idx) => (
            <div
              key={idx}
              className="course-card glass-panel glass-panel-interactive"
              onClick={() => setSelectedCourseCode(item.code)}
            >
              <div className="card-top">
                <span className="card-code-badge">{item.code}</span>
                <span className="card-credits-badge">{item.credits} Credits</span>
              </div>

              <h3 className="card-title">{item.name}</h3>

              <div className="card-instructor">
                <User size={15} />
                <span>{item.instructor || 'Staff Instructor'}</span>
              </div>

              {item.description && (
                <p className="card-desc">
                  {item.description.length > 120
                    ? item.description.substring(0, 120) + '...'
                    : item.description}
                </p>
              )}

              {item.prerequisites && item.prerequisites.length > 0 && (
                <div className="card-prereqs">
                  <span className="prereq-label">Prereqs:</span>
                  <div className="prereq-tags">
                    {item.prerequisites.map((p, pIdx) => (
                      <span key={pIdx} className="mini-tag">{p}</span>
                    ))}
                  </div>
                </div>
              )}

              <div className="card-footer">
                <span className="view-detail-text">View Full Syllabus & Reviews</span>
                <ChevronRight size={16} />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Modal */}
      {selectedCourseCode && (
        <CourseDetailModal
          courseCode={selectedCourseCode}
          onClose={() => setSelectedCourseCode(null)}
        />
      )}
    </div>
  );
};

export default CourseCatalog;

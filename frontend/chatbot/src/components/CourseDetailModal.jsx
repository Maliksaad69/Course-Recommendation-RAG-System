import React, { useEffect, useState } from 'react';
import { X, BookOpen, User, Calendar, Award, CheckCircle, FileText, Star, MessageSquare } from 'lucide-react';

import { API_BASE_URL } from '../config';

const CourseDetailModal = ({ courseCode, onClose }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!courseCode) return;
    setLoading(true);
    fetch(`${API_BASE_URL}/courses/${courseCode}`)
      .then((res) => {
        if (!res.ok) throw new Error('Failed to fetch course details');
        return res.json();
      })
      .then((resData) => {
        setData(resData);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, [courseCode]);

  if (!courseCode) return null;

  const course = data?.course?.course || {};
  const fullObj = data?.course || {};
  const reviews = data?.reviews || [];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-content glass-panel" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div>
            <span className="course-code-badge">{course.code || courseCode}</span>
            <h2 className="modal-title">{course.name || 'Course Information'}</h2>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {loading ? (
          <div className="modal-body loading-state">
            <div className="spinner"></div>
            <p>Fetching syllabus and student feedback...</p>
          </div>
        ) : error ? (
          <div className="modal-body error-state">
            <p className="error-text">{error}</p>
          </div>
        ) : (
          <div className="modal-body">
            {/* Meta Grid */}
            <div className="meta-grid">
              <div className="meta-item">
                <User size={16} className="meta-icon" />
                <div>
                  <span className="meta-label">Instructor</span>
                  <p className="meta-val">{course.instructor || 'N/A'}</p>
                </div>
              </div>
              <div className="meta-item">
                <Award size={16} className="meta-icon" />
                <div>
                  <span className="meta-label">Credits</span>
                  <p className="meta-val">{course.credits || 'N/A'}</p>
                </div>
              </div>
              <div className="meta-item">
                <Calendar size={16} className="meta-icon" />
                <div>
                  <span className="meta-label">Semester / Year</span>
                  <p className="meta-val">{course.semester} {course.year}</p>
                </div>
              </div>
            </div>

            {/* Description */}
            {fullObj.description && (
              <div className="section-block">
                <h3>Description</h3>
                <p className="description-text">{fullObj.description}</p>
              </div>
            )}

            {/* Prerequisites */}
            {fullObj.prerequisites && fullObj.prerequisites.length > 0 && (
              <div className="section-block">
                <h3>Prerequisites</h3>
                <div className="tag-list">
                  {fullObj.prerequisites.map((p, idx) => (
                    <span key={idx} className="prereq-tag">{p}</span>
                  ))}
                </div>
              </div>
            )}

            {/* Objectives & Learning Outcomes */}
            {fullObj.objectives && fullObj.objectives.length > 0 && (
              <div className="section-block">
                <h3>Learning Objectives</h3>
                <ul className="custom-list">
                  {fullObj.objectives.map((obj, idx) => (
                    <li key={idx}>
                      <CheckCircle size={15} className="list-icon" />
                      <span>{obj}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Grading Breakdown */}
            {fullObj.grading && fullObj.grading.length > 0 && (
              <div className="section-block">
                <h3>Grading Breakdown</h3>
                <div className="grading-grid">
                  {fullObj.grading.map((g, idx) => (
                    <div key={idx} className="grading-card">
                      <span className="grading-component">{g.component}</span>
                      <span className="grading-pct">{g.percentage}%</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Textbooks */}
            {fullObj.textbooks && fullObj.textbooks.length > 0 && (
              <div className="section-block">
                <h3>Required Textbooks</h3>
                <div className="textbook-list">
                  {fullObj.textbooks.map((tb, idx) => (
                    <div key={idx} className="textbook-item">
                      <FileText size={16} className="tb-icon" />
                      <div>
                        <strong>{tb.title}</strong>
                        <p className="tb-author">by {Array.isArray(tb.authors) ? tb.authors.join(', ') : tb.authors} ({tb.year || 'N/A'})</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Student Reviews Section */}
            <div className="section-block reviews-section">
              <div className="section-header-row">
                <h3>Student Reviews & Feedback</h3>
                <span className="badge-count">{reviews.length} Reviews</span>
              </div>

              {reviews.length === 0 ? (
                <p className="no-reviews">No direct student reviews indexed for this course code yet.</p>
              ) : (
                <div className="reviews-list">
                  {reviews.map((r, idx) => (
                    <div key={idx} className="review-card glass-panel">
                      <div className="review-card-header">
                        <div className="reviewer-info">
                          <MessageSquare size={16} className="rev-icon" />
                          <span>Student ({r.student?.year_of_study || 'N/A'} Year)</span>
                        </div>
                        {r.gpa_range && (
                          <span className="gpa-badge">GPA: {r.gpa_range}</span>
                        )}
                      </div>
                      <p className="review-text">{r.review}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CourseDetailModal;

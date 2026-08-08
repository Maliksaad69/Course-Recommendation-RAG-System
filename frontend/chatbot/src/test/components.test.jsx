import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import CourseCatalog from '../components/CourseCatalog';
import ChatInterface from '../components/ChatInterface';
import BackendStats from '../components/BackendStats';
import CourseDetailModal from '../components/CourseDetailModal';
import Navbar from '../components/Navbar';

const mockCourses = [
  {
    code: 'CS101',
    name: 'Introduction to Computer Science',
    instructor: 'Dr. Alan Turing',
    credits: 3,
    semester: 'Fall',
    year: 2026,
    prerequisites: ['None'],
    description: 'Basic principles of computing and programming.',
  },
  {
    code: 'POL246',
    name: 'Political Theory & Ethics',
    instructor: 'Prof. John Locke',
    credits: 4,
    semester: 'Spring',
    year: 2026,
    prerequisites: ['POL101'],
    description: 'Ethics in modern statecraft and governance.',
  },
];

describe('Frontend Component Comprehensive Tests', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders CourseCatalog and filters courses by search query', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockCourses,
    });

    render(<CourseCatalog />);

    expect(screen.getByText(/Loading course catalog.../i)).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText('CS101')).toBeInTheDocument();
      expect(screen.getByText('POL246')).toBeInTheDocument();
    });

    const searchInput = screen.getByPlaceholderText(/Search by code, title, or instructor.../i);
    fireEvent.change(searchInput, { target: { value: 'Computer Science' } });

    expect(screen.getByText('CS101')).toBeInTheDocument();
    expect(screen.queryByText('POL246')).not.toBeInTheDocument();
  });

  it('renders ChatInterface and handles query submission success', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        answer: 'CS101 covers python and algorithms.',
        provider: 'groq',
        model: 'llama3-70b',
        retrieved_chunks: [
          {
            score: 0.92,
            payload: { type: 'syllabus', course_code: 'CS101' },
            text: 'CS101 overview chunk',
          },
        ],
      }),
    });

    render(<ChatInterface selectedProvider="auto" setSelectedProvider={() => {}} />);

    expect(screen.getByText(/Welcome to NASTP Academic AI Advisor/i)).toBeInTheDocument();

    const input = screen.getByPlaceholderText(/Ask about courses, syllabi/i);
    fireEvent.change(input, { target: { value: 'What is CS101?' } });

    const sendBtn = screen.getByRole('button', { name: '' });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByText(/CS101 covers python and algorithms/i)).toBeInTheDocument();
    });
  });

  it('renders Navbar correctly and triggers navigation callbacks', () => {
    const setActiveTab = vi.fn();
    const setSelectedProvider = vi.fn();
    const stats = { status: 'online', total_courses: 42 };

    render(
      <Navbar
        activeTab="chat"
        setActiveTab={setActiveTab}
        stats={stats}
        selectedProvider="auto"
        setSelectedProvider={setSelectedProvider}
      />
    );

    expect(screen.getByText('Course Advisor AI')).toBeInTheDocument();
    expect(screen.getByText('Backend Ready')).toBeInTheDocument();

    const catalogTabBtn = screen.getByText('Course Catalog');
    fireEvent.click(catalogTabBtn);
    expect(setActiveTab).toHaveBeenCalledWith('catalog');
  });

  it('renders BackendStats and handles data re-ingestion trigger', async () => {
    const refreshStats = vi.fn();
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ message: 'Ingestion started!' }),
    });

    const stats = {
      status: 'online',
      qdrant_url: 'http://localhost:6333',
      total_courses: 10,
      total_reviews: 25,
      mistral_available: true,
      groq_available: true,
    };

    render(<BackendStats stats={stats} refreshStats={refreshStats} />);

    expect(screen.getByText('Vector Database & Backend Health')).toBeInTheDocument();
    expect(screen.getByText('10 Courses')).toBeInTheDocument();

    const ingestBtn = screen.getByRole('button', { name: /Trigger Re-Ingestion/i });
    fireEvent.click(ingestBtn);

    await waitFor(() => {
      expect(screen.getByText(/Triggering ingestion pipeline/i)).toBeInTheDocument();
    });
  });

  it('renders CourseDetailModal and displays course syllabus data', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        course: {
          course: { code: 'CS101', name: 'Intro CS', instructor: 'Dr. Turing', credits: 3, semester: 'Fall', year: 2026 },
          description: 'Fundamental CS course.',
          prerequisites: ['None'],
        },
        reviews: [
          { student: { year_of_study: '1st' }, gpa_range: '3.5-4.0', review: 'Great course!' },
        ],
      }),
    });

    render(<CourseDetailModal courseCode="CS101" onClose={() => {}} />);

    await waitFor(() => {
      expect(screen.getByText('Intro CS')).toBeInTheDocument();
      expect(screen.getByText('Fundamental CS course.')).toBeInTheDocument();
      expect(screen.getByText('Great course!')).toBeInTheDocument();
    });
  });
});

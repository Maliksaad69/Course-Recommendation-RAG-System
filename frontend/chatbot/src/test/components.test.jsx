import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import CourseCatalog from '../components/CourseCatalog';
import ChatInterface from '../components/ChatInterface';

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

describe('Frontend Component Tests', () => {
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

    const sendBtn = screen.getByRole('button', { name: '' }); // send button
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByText(/CS101 covers python and algorithms/i)).toBeInTheDocument();
    });
  });
});

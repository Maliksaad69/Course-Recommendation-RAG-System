import React from "react";

const suggestions = [
  {
    icon: "draw",
    text: "Design a home office setup for remote work under $5000.",
  },
  {
    icon: "code",
    text: "Help me build a React application from scratch.",
  },
  {
    icon: "lightbulb",
    text: "Give me some creative ideas for my next project.",
  },
  {
    icon: "summarize",
    text: "Summarize this document for me.",
  },
];

const Suggestions = () => {
  return (
    <ul className="suggestions">
      {suggestions.map((suggestion, index) => (
        <li key={index} className="suggestion-item">
          <span className="material-symbols-outlined">
            {suggestion.icon}
          </span>

          <p className="text">{suggestion.text}</p>
        </li>
      ))}
    </ul>
  );
};

export default Suggestions;
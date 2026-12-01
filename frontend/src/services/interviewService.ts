import type {
  AnswerEvaluation,
  InterviewConfig,
  InterviewQuestion,
} from "../types/interview";

const QUESTION_BANK: InterviewQuestion[] = [
  {
    id: "q-1",
    category: "Core Concepts",
    prompt: "How do asynchronous promises and async/await handle errors in modern JavaScript/TypeScript?",
    options: [
      "Using try/catch blocks around awaited promises",
      "Ignoring rejected promises automatically",
      "Blocking the main thread with sleep loops",
      "Replacing all functions with global variables",
    ],
    correctOption: "Using try/catch blocks around awaited promises",
  },
  {
    id: "q-2",
    category: "System & APIs",
    prompt: "What makes a REST API endpoint clean, predictable, and maintainable?",
    options: [
      "Proper HTTP status codes, input validation, and consistent JSON errors",
      "Returning HTTP 200 for every failure",
      "Storing passwords in plain text query strings",
      "Skipping authentication on all routes",
    ],
    correctOption: "Proper HTTP status codes, input validation, and consistent JSON errors",
  },
  {
    id: "q-3",
    category: "Databases",
    prompt: "When do you choose indexing and normalization in a relational database?",
    options: [
      "To reduce data duplication and speed up frequent query lookups",
      "To slow down read queries intentionally",
      "Only when there are zero tables",
      "To delete foreign key constraints",
    ],
    correctOption: "To reduce data duplication and speed up frequent query lookups",
  },
  {
    id: "q-4",
    category: "Debugging",
    prompt: "How do you systematically debug a UI component that is not rendering or updating?",
    options: [
      "Check console/build errors, verify component exports/routes, and inspect state flow",
      "Delete node_modules without reading error logs",
      "Guess random CSS properties",
      "Disable all event listeners permanently",
    ],
    correctOption: "Check console/build errors, verify component exports/routes, and inspect state flow",
  },
  {
    id: "q-5",
    category: "Behavioral",
    prompt: "Describe a technical trade-off you made using the STAR (Situation, Task, Action, Result) approach.",
    options: [
      "State context, goal, concrete action taken, and measurable outcome",
      "Blame teammates without explaining actions",
      "Give a one-word answer",
      "Skip the result completely",
    ],
    correctOption: "State context, goal, concrete action taken, and measurable outcome",
  },
];

export const interviewService = {
  getQuestions(config: InterviewConfig): InterviewQuestion[] {
    const count = Math.max(1, Math.min(config.questionCount, QUESTION_BANK.length));
    return QUESTION_BANK.slice(0, count).map((q, idx) => ({
      ...q,
      prompt:
        idx === 0
          ? `[${config.role} · ${config.experience}] ${q.prompt}`
          : q.prompt,
    }));
  },

  evaluateAnswer(question: InterviewQuestion, userAnswer: string): AnswerEvaluation {
    const trimmed = userAnswer.trim();
    if (!trimmed) {
      return {
        questionId: question.id,
        userAnswer: "",
        score: 25,
        strengths: ["Attempted the prompt flow."],
        improvements: [
          "Provide a concrete explanation or select an option before moving on.",
          "Include an example from your projects.",
        ],
        sampleAnswer:
          question.correctOption ??
          "Break down the concept clearly, explain trade-offs, and give one practical example.",
      };
    }

    const lengthBonus = Math.min(35, Math.floor(trimmed.length / 8));
    const mcqBonus =
      question.correctOption && trimmed === question.correctOption ? 25 : 0;
    const score = Math.min(96, 45 + lengthBonus + mcqBonus);

    return {
      questionId: question.id,
      userAnswer: trimmed,
      score,
      strengths: [
        "Clear response structure addressing the prompt.",
        "Shows practical awareness of developer workflows.",
      ],
      improvements: [
        "Add one concrete edge case or performance consideration.",
        "Keep key takeaways concise and easy to scan.",
      ],
      sampleAnswer:
        question.correctOption ??
        "Start with a direct summary, explain the underlying mechanism, mention edge cases, and conclude with a real example.",
    };
  },
};
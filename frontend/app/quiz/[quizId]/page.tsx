"use client";

import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Navbar } from "@/components/landing/Navbar";
import { 
  Clock, CheckCircle2, XCircle, ChevronRight, 
  ChevronLeft, AlertCircle, Trophy, RotateCcw,
  Brain
} from "lucide-react";

interface Option {
  id: string;
  text: string;
}

interface Question {
  id: number;
  question_text: string;
  question_type: string;
  difficulty: string;
  options: Option[];
  points: number;
}

interface QuizData {
  quiz_id: number;
  title: string;
  description: string;
  time_limit_minutes: number | null;
  questions: Question[];
  total_questions: number;
  adapted_for_performance: boolean;
}

interface QuizResult {
  score: number;
  max_score: number;
  percentage: number;
  passed: boolean;
  question_results: {
    question_id: number;
    user_answer: string;
    is_correct: boolean;
    correct_answer: string;
    explanation: string;
    points_earned: number;
    points_possible: number;
  }[];
  ai_feedback?: string;
}

export default function QuizPage() {
  const params = useParams();
  const router = useRouter();
  const quizId = params.quizId as string;

  const [quiz, setQuiz] = useState<QuizData | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string | string[]>>({});
  const [timeLeft, setTimeLeft] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<QuizResult | null>(null);
  const [showExplanation, setShowExplanation] = useState<number | null>(null);

  // Fetch quiz data
  useEffect(() => {
    const fetchQuiz = async () => {
      try {
        // Try adaptive quiz endpoint
        const res = await fetch(`http://localhost:8000/assessment/quizzes/${quizId}/adaptive?num_questions=5`);
        if (!res.ok) throw new Error("Failed to fetch");
        const data = await res.json();
        setQuiz(data);
        if (data.time_limit_minutes) {
          setTimeLeft(data.time_limit_minutes * 60);
        }
      } catch (e) {
        // Demo data
        setQuiz({
          quiz_id: parseInt(quizId),
          title: "AI History Quiz",
          description: "Test your knowledge of AI history",
          time_limit_minutes: 10,
          total_questions: 5,
          adapted_for_performance: true,
          questions: [
            {
              id: 1,
              question_text: "In what year was the term 'Artificial Intelligence' coined?",
              question_type: "multiple_choice",
              difficulty: "easy",
              options: [
                { id: "a", text: "1943" },
                { id: "b", text: "1950" },
                { id: "c", text: "1956" },
                { id: "d", text: "1965" },
              ],
              points: 1,
            },
            {
              id: 2,
              question_text: "Who proposed the Turing Test?",
              question_type: "multiple_choice",
              difficulty: "easy",
              options: [
                { id: "a", text: "John McCarthy" },
                { id: "b", text: "Alan Turing" },
                { id: "c", text: "Marvin Minsky" },
                { id: "d", text: "Herbert Simon" },
              ],
              points: 1,
            },
            {
              id: 3,
              question_text: "What was ELIZA?",
              question_type: "multiple_choice",
              difficulty: "medium",
              options: [
                { id: "a", text: "The first chess-playing computer" },
                { id: "b", text: "An early chatbot program" },
                { id: "c", text: "A neural network" },
                { id: "d", text: "A robotics platform" },
              ],
              points: 1,
            },
            {
              id: 4,
              question_text: "The periods of reduced AI funding are called 'AI Winters'.",
              question_type: "true_false",
              difficulty: "easy",
              options: [
                { id: "true", text: "True" },
                { id: "false", text: "False" },
              ],
              points: 1,
            },
            {
              id: 5,
              question_text: "Which deep learning architecture revolutionized NLP in 2017?",
              question_type: "multiple_choice",
              difficulty: "hard",
              options: [
                { id: "a", text: "CNN" },
                { id: "b", text: "RNN" },
                { id: "c", text: "Transformer" },
                { id: "d", text: "GAN" },
              ],
              points: 2,
            },
          ],
        });
        setTimeLeft(10 * 60); // 10 minutes
      } finally {
        setLoading(false);
      }
    };

    fetchQuiz();
  }, [quizId]);

  // Timer countdown
  useEffect(() => {
    if (timeLeft === null || timeLeft <= 0 || result) return;

    const timer = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev === null || prev <= 1) {
          clearInterval(timer);
          handleSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [timeLeft, result]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  const handleAnswer = (questionId: number, answer: string) => {
    setAnswers((prev) => ({ ...prev, [questionId]: answer }));
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      // In production, call API
      await new Promise((resolve) => setTimeout(resolve, 1000));
      
      // Demo result calculation
      const correctAnswers: Record<number, string> = {
        1: "c",
        2: "b",
        3: "b",
        4: "true",
        5: "c",
      };

      const questionResults = quiz?.questions.map((q) => {
        const userAnswer = answers[q.id] || "";
        const isCorrect = userAnswer === correctAnswers[q.id];
        return {
          question_id: q.id,
          user_answer: userAnswer as string,
          is_correct: isCorrect,
          correct_answer: correctAnswers[q.id],
          explanation: getExplanation(q.id),
          points_earned: isCorrect ? q.points : 0,
          points_possible: q.points,
        };
      }) || [];

      const totalPoints = questionResults.reduce((sum, r) => sum + r.points_earned, 0);
      const maxPoints = questionResults.reduce((sum, r) => sum + r.points_possible, 0);
      const percentage = Math.round((totalPoints / maxPoints) * 100);

      setResult({
        score: totalPoints,
        max_score: maxPoints,
        percentage,
        passed: percentage >= 70,
        question_results: questionResults,
        ai_feedback: percentage >= 80 
          ? "Excellent work! You have a strong understanding of AI history."
          : percentage >= 60
          ? "Good effort! Review the sections on AI winters and modern developments."
          : "Keep studying! Focus on the early history and key milestones of AI.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  const getExplanation = (questionId: number): string => {
    const explanations: Record<number, string> = {
      1: "The term 'Artificial Intelligence' was coined by John McCarthy at the Dartmouth Conference in 1956.",
      2: "Alan Turing proposed the Turing Test in his 1950 paper 'Computing Machinery and Intelligence'.",
      3: "ELIZA was one of the first chatbots, created by Joseph Weizenbaum at MIT in 1966.",
      4: "AI Winters refer to periods when AI research funding and interest declined significantly.",
      5: "The Transformer architecture, introduced in the 'Attention Is All You Need' paper (2017), revolutionized NLP.",
    };
    return explanations[questionId] || "";
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case "easy":
        return "text-green-400 bg-green-500/20";
      case "medium":
        return "text-yellow-400 bg-yellow-500/20";
      case "hard":
        return "text-red-400 bg-red-500/20";
      default:
        return "text-slate-400 bg-slate-500/20";
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-900 text-white">
        <Navbar />
        <div className="flex items-center justify-center pt-32">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
        </div>
      </div>
    );
  }

  if (!quiz) {
    return (
      <div className="min-h-screen bg-slate-900 text-white">
        <Navbar />
        <div className="flex flex-col items-center justify-center pt-32">
          <p className="text-slate-400 mb-4">Quiz not found</p>
          <Link href="/learning" className="text-cyan-400 hover:underline">
            Back to learning
          </Link>
        </div>
      </div>
    );
  }

  // Result Screen
  if (result) {
    return (
      <div className="min-h-screen bg-slate-900 text-white">
        <Navbar />
        
        <main className="pt-24 pb-12 px-6">
          <div className="max-w-3xl mx-auto">
            {/* Result Header */}
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="text-center mb-8"
            >
              <div className={`inline-flex items-center justify-center w-20 h-20 rounded-full mb-4 ${
                result.passed ? "bg-green-500/20" : "bg-red-500/20"
              }`}>
                {result.passed ? (
                  <Trophy className="w-10 h-10 text-green-400" />
                ) : (
                  <RotateCcw className="w-10 h-10 text-red-400" />
                )}
              </div>
              
              <h1 className="text-3xl font-bold mb-2">
                {result.passed ? "Congratulations!" : "Keep Practicing!"}
              </h1>
              
              <div className="text-6xl font-bold mb-4">
                <span className={result.passed ? "text-green-400" : "text-red-400"}>
                  {result.percentage}%
                </span>
              </div>
              
              <p className="text-slate-400">
                You scored {result.score} out of {result.max_score} points
              </p>
            </motion.div>

            {/* AI Feedback */}
            {result.ai_feedback && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="bg-cyan-500/10 border border-cyan-500/20 rounded-2xl p-6 mb-8"
              >
                <div className="flex items-center gap-2 text-cyan-400 mb-2">
                  <Brain className="w-5 h-5" />
                  <span className="font-medium">AI Tutor Feedback</span>
                </div>
                <p className="text-slate-300">{result.ai_feedback}</p>
              </motion.div>
            )}

            {/* Question Results */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="space-y-4 mb-8"
            >
              <h2 className="text-xl font-semibold">Review Answers</h2>
              
              {quiz.questions.map((question, index) => {
                const qResult = result.question_results.find((r) => r.question_id === question.id);
                
                return (
                  <div
                    key={question.id}
                    className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl overflow-hidden"
                  >
                    <button
                      onClick={() => setShowExplanation(showExplanation === question.id ? null : question.id)}
                      className="w-full p-4 flex items-center justify-between hover:bg-slate-700/30 transition-colors"
                    >
                      <div className="flex items-center gap-3">
                        {qResult?.is_correct ? (
                          <CheckCircle2 className="w-6 h-6 text-green-500" />
                        ) : (
                          <XCircle className="w-6 h-6 text-red-500" />
                        )}
                        <span>Question {index + 1}</span>
                      </div>
                      <span className="text-sm text-slate-400">
                        {qResult?.points_earned}/{qResult?.points_possible} pts
                      </span>
                    </button>
                    
                    {showExplanation === question.id && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        className="p-4 border-t border-slate-700/50"
                      >
                        <p className="text-slate-300 mb-3">{question.question_text}</p>
                        
                        <div className="space-y-2 text-sm">
                          <div className="flex gap-2">
                            <span className="text-slate-500">Your answer:</span>
                            <span className={qResult?.is_correct ? "text-green-400" : "text-red-400"}>
                              {question.options.find((o) => o.id === qResult?.user_answer)?.text || "Not answered"}
                            </span>
                          </div>
                          {!qResult?.is_correct && (
                            <div className="flex gap-2">
                              <span className="text-slate-500">Correct answer:</span>
                              <span className="text-green-400">
                                {question.options.find((o) => o.id === qResult?.correct_answer)?.text}
                              </span>
                            </div>
                          )}
                        </div>
                        
                        <div className="mt-3 p-3 bg-slate-700/30 rounded-lg">
                          <span className="text-cyan-400 text-sm">Explanation: </span>
                          <span className="text-slate-300 text-sm">{qResult?.explanation}</span>
                        </div>
                      </motion.div>
                    )}
                  </div>
                );
              })}
            </motion.div>

            {/* Actions */}
            <div className="flex gap-4 justify-center">
              <Link
                href="/learning"
                className="px-6 py-3 bg-slate-700 hover:bg-slate-600 rounded-xl font-medium transition-colors"
              >
                Back to Learning
              </Link>
              <button
                onClick={() => {
                  setResult(null);
                  setAnswers({});
                  setCurrentQuestionIndex(0);
                  if (quiz.time_limit_minutes) {
                    setTimeLeft(quiz.time_limit_minutes * 60);
                  }
                }}
                className="px-6 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl font-medium hover:opacity-90 transition-opacity"
              >
                Try Again
              </button>
            </div>
          </div>
        </main>
      </div>
    );
  }

  // Quiz Screen
  const currentQuestion = quiz.questions[currentQuestionIndex];
  const answeredCount = Object.keys(answers).length;
  const progress = (answeredCount / quiz.total_questions) * 100;

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <Navbar />
      
      <main className="pt-24 pb-12 px-6">
        <div className="max-w-3xl mx-auto">
          {/* Quiz Header */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6 mb-6"
          >
            <div className="flex items-center justify-between mb-4">
              <div>
                <h1 className="text-xl font-bold">{quiz.title}</h1>
                {quiz.adapted_for_performance && (
                  <span className="text-xs text-cyan-400 flex items-center gap-1 mt-1">
                    <Brain className="w-3 h-3" />
                    Adaptive Quiz
                  </span>
                )}
              </div>
              
              {timeLeft !== null && (
                <div className={`flex items-center gap-2 px-4 py-2 rounded-lg ${
                  timeLeft < 60 ? "bg-red-500/20 text-red-400" : "bg-slate-700"
                }`}>
                  <Clock className="w-5 h-5" />
                  <span className="font-mono font-bold">{formatTime(timeLeft)}</span>
                </div>
              )}
            </div>

            {/* Progress Bar */}
            <div className="flex items-center gap-4">
              <div className="flex-1 h-2 bg-slate-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-cyan-500 to-purple-500 transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <span className="text-sm text-slate-400">
                {answeredCount}/{quiz.total_questions}
              </span>
            </div>
          </motion.div>

          {/* Question */}
          <AnimatePresence mode="wait">
            <motion.div
              key={currentQuestion.id}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6"
            >
              <div className="flex items-center gap-3 mb-4">
                <span className="px-3 py-1 bg-slate-700 rounded-lg text-sm">
                  Question {currentQuestionIndex + 1} of {quiz.total_questions}
                </span>
                <span className={`px-3 py-1 rounded-lg text-xs capitalize ${getDifficultyColor(currentQuestion.difficulty)}`}>
                  {currentQuestion.difficulty}
                </span>
                <span className="text-sm text-slate-400 ml-auto">
                  {currentQuestion.points} {currentQuestion.points === 1 ? "point" : "points"}
                </span>
              </div>

              <h2 className="text-xl mb-6">{currentQuestion.question_text}</h2>

              {/* Options */}
              <div className="space-y-3">
                {currentQuestion.options.map((option) => (
                  <button
                    key={option.id}
                    onClick={() => handleAnswer(currentQuestion.id, option.id)}
                    className={`w-full p-4 rounded-xl text-left transition-all ${
                      answers[currentQuestion.id] === option.id
                        ? "bg-cyan-500/20 border-2 border-cyan-500"
                        : "bg-slate-700/50 border-2 border-transparent hover:bg-slate-700"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                        answers[currentQuestion.id] === option.id
                          ? "bg-cyan-500 text-white"
                          : "bg-slate-600"
                      }`}>
                        {option.id.toUpperCase()}
                      </span>
                      <span>{option.text}</span>
                    </div>
                  </button>
                ))}
              </div>
            </motion.div>
          </AnimatePresence>

          {/* Navigation */}
          <div className="flex items-center justify-between mt-6">
            <button
              onClick={() => setCurrentQuestionIndex((prev) => Math.max(0, prev - 1))}
              disabled={currentQuestionIndex === 0}
              className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              <ChevronLeft className="w-5 h-5" />
              Previous
            </button>

            <div className="flex gap-2">
              {quiz.questions.map((_, index) => (
                <button
                  key={index}
                  onClick={() => setCurrentQuestionIndex(index)}
                  className={`w-8 h-8 rounded-lg text-sm font-medium transition-colors ${
                    index === currentQuestionIndex
                      ? "bg-cyan-500 text-white"
                      : answers[quiz.questions[index].id]
                      ? "bg-green-500/20 text-green-400"
                      : "bg-slate-700 text-slate-400"
                  }`}
                >
                  {index + 1}
                </button>
              ))}
            </div>

            {currentQuestionIndex === quiz.total_questions - 1 ? (
              <button
                onClick={handleSubmit}
                disabled={submitting || answeredCount < quiz.total_questions}
                className="px-6 py-2 rounded-lg bg-gradient-to-r from-cyan-500 to-purple-500 hover:opacity-90 transition-opacity disabled:opacity-50 flex items-center gap-2"
              >
                {submitting ? "Submitting..." : "Submit Quiz"}
              </button>
            ) : (
              <button
                onClick={() => setCurrentQuestionIndex((prev) => Math.min(quiz.total_questions - 1, prev + 1))}
                className="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 transition-colors flex items-center gap-2"
              >
                Next
                <ChevronRight className="w-5 h-5" />
              </button>
            )}
          </div>

          {/* Warning if not all answered */}
          {answeredCount < quiz.total_questions && (
            <div className="mt-4 flex items-center gap-2 text-yellow-400 text-sm justify-center">
              <AlertCircle className="w-4 h-4" />
              {quiz.total_questions - answeredCount} question(s) unanswered
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import { Navbar } from "@/components/landing/Navbar";
import {
  MessageSquare, Target, TrendingUp, Calendar,
  Plus, CheckCircle2, Circle, Clock, Send,
  Sparkles, ChevronRight, Award, Flame
} from "lucide-react";

interface Goal {
  id: number;
  title: string;
  description: string;
  status: string;
  priority: string;
  progress_percentage: number;
  target_date: string | null;
  milestones: {
    id: number;
    title: string;
    is_completed: boolean;
    order: number;
  }[];
}

interface ChatMessage {
  id?: number;
  role: "user" | "assistant";
  content: string;
  created_at?: string;
}

interface GoalStats {
  total_goals: number;
  completed: number;
  active: number;
  completion_rate: number;
  average_progress: number;
}

export default function CoachingPage() {
  // Tab state
  const [activeTab, setActiveTab] = useState<"chat" | "goals">("chat");
  
  // Chat state
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content: "Hi! I'm your AI learning coach. I'm here to help you set goals, develop study strategies, and stay motivated on your learning journey. What would you like to work on today?"
    }
  ]);
  const [inputMessage, setInputMessage] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);
  
  // Goals state
  const [goals, setGoals] = useState<Goal[]>([]);
  const [goalStats, setGoalStats] = useState<GoalStats | null>(null);
  const [showNewGoalForm, setShowNewGoalForm] = useState(false);
  const [newGoalTitle, setNewGoalTitle] = useState("");
  const [newGoalDescription, setNewGoalDescription] = useState("");
  
  // Loading states
  const [loadingGoals, setLoadingGoals] = useState(true);

  useEffect(() => {
    fetchGoals();
    fetchStats();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const fetchGoals = async () => {
    try {
      const res = await fetch("http://localhost:8000/coaching/goals");
      if (res.ok) {
        const data = await res.json();
        setGoals(data);
      }
    } catch (e) {
      // Demo data
      setGoals([
        {
          id: 1,
          title: "Complete AI Fundamentals Course",
          description: "Finish all modules and pass the final assessment",
          status: "active",
          priority: "high",
          progress_percentage: 65,
          target_date: "2026-02-15",
          milestones: [
            { id: 1, title: "Complete Chapter 1", is_completed: true, order: 1 },
            { id: 2, title: "Complete Chapter 2", is_completed: true, order: 2 },
            { id: 3, title: "Complete Chapter 3", is_completed: false, order: 3 },
            { id: 4, title: "Pass Final Quiz", is_completed: false, order: 4 },
          ]
        },
        {
          id: 2,
          title: "Daily Learning Habit",
          description: "Study for at least 30 minutes every day",
          status: "active",
          priority: "medium",
          progress_percentage: 40,
          target_date: null,
          milestones: []
        }
      ]);
    } finally {
      setLoadingGoals(false);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch("http://localhost:8000/coaching/stats");
      if (res.ok) {
        const data = await res.json();
        setGoalStats(data.goals);
      }
    } catch (e) {
      setGoalStats({
        total_goals: 5,
        completed: 3,
        active: 2,
        completion_rate: 60,
        average_progress: 52.5
      });
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;
    
    const userMessage: ChatMessage = { role: "user", content: inputMessage };
    setMessages(prev => [...prev, userMessage]);
    setInputMessage("");
    setIsTyping(true);

    try {
      const res = await fetch("http://localhost:8000/coaching/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: inputMessage })
      });

      if (res.ok) {
        const data = await res.json();
        setMessages(prev => [...prev, { role: "assistant", content: data.response }]);
      } else {
        throw new Error("Failed to get response");
      }
    } catch (e) {
      // Demo response
      setTimeout(() => {
        const demoResponses = [
          "That's a great goal! Let me help you break it down into manageable steps. What's the first thing you think you need to do to get started?",
          "I understand how you feel. Learning can be challenging, but remember - every expert was once a beginner. What specific topic are you finding difficult?",
          "Excellent progress! You're doing really well. Keep up the momentum! Would you like me to suggest some strategies to maintain your learning streak?",
          "Setting daily goals can really help with consistency. How about we create a simple daily routine that works with your schedule?"
        ];
        const randomResponse = demoResponses[Math.floor(Math.random() * demoResponses.length)];
        setMessages(prev => [...prev, { role: "assistant", content: randomResponse }]);
      }, 1500);
    } finally {
      setIsTyping(false);
    }
  };

  const handleCreateGoal = async () => {
    if (!newGoalTitle.trim()) return;

    const newGoal: Goal = {
      id: Date.now(),
      title: newGoalTitle,
      description: newGoalDescription,
      status: "active",
      priority: "medium",
      progress_percentage: 0,
      target_date: null,
      milestones: []
    };

    setGoals(prev => [newGoal, ...prev]);
    setNewGoalTitle("");
    setNewGoalDescription("");
    setShowNewGoalForm(false);
  };

  const toggleMilestone = (goalId: number, milestoneId: number) => {
    setGoals(prev => prev.map(goal => {
      if (goal.id === goalId) {
        const updatedMilestones = goal.milestones.map(m => 
          m.id === milestoneId ? { ...m, is_completed: !m.is_completed } : m
        );
        const completed = updatedMilestones.filter(m => m.is_completed).length;
        const progress = updatedMilestones.length > 0 
          ? Math.round((completed / updatedMilestones.length) * 100)
          : goal.progress_percentage;
        
        return { ...goal, milestones: updatedMilestones, progress_percentage: progress };
      }
      return goal;
    }));
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "high": return "text-red-400 bg-red-500/20";
      case "medium": return "text-yellow-400 bg-yellow-500/20";
      case "low": return "text-green-400 bg-green-500/20";
      default: return "text-slate-400 bg-slate-500/20";
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <Navbar />
      
      <main className="pt-24 pb-12 px-6">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <h1 className="text-4xl font-bold mb-2">
              AI <span className="text-gradient">Coach</span>
            </h1>
            <p className="text-slate-400">
              Your personal learning companion for goals, motivation, and growth
            </p>
          </motion.div>

          {/* Stats Bar */}
          {goalStats && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8"
            >
              <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-cyan-500/20 flex items-center justify-center">
                    <Target className="w-5 h-5 text-cyan-400" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold">{goalStats.active}</p>
                    <p className="text-xs text-slate-400">Active Goals</p>
                  </div>
                </div>
              </div>
              
              <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                    <Award className="w-5 h-5 text-green-400" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold">{goalStats.completed}</p>
                    <p className="text-xs text-slate-400">Completed</p>
                  </div>
                </div>
              </div>
              
              <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
                    <TrendingUp className="w-5 h-5 text-purple-400" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold">{goalStats.completion_rate}%</p>
                    <p className="text-xs text-slate-400">Success Rate</p>
                  </div>
                </div>
              </div>
              
              <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-orange-500/20 flex items-center justify-center">
                    <Flame className="w-5 h-5 text-orange-400" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold">{goalStats.average_progress}%</p>
                    <p className="text-xs text-slate-400">Avg Progress</p>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {/* Tab Navigation */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="flex gap-2 mb-6"
          >
            <button
              onClick={() => setActiveTab("chat")}
              className={`px-6 py-3 rounded-xl font-medium flex items-center gap-2 transition-colors ${
                activeTab === "chat"
                  ? "bg-gradient-to-r from-cyan-500 to-purple-500 text-white"
                  : "bg-slate-800/50 text-slate-400 hover:text-white"
              }`}
            >
              <MessageSquare className="w-5 h-5" />
              AI Coach Chat
            </button>
            <button
              onClick={() => setActiveTab("goals")}
              className={`px-6 py-3 rounded-xl font-medium flex items-center gap-2 transition-colors ${
                activeTab === "goals"
                  ? "bg-gradient-to-r from-cyan-500 to-purple-500 text-white"
                  : "bg-slate-800/50 text-slate-400 hover:text-white"
              }`}
            >
              <Target className="w-5 h-5" />
              My Goals
            </button>
          </motion.div>

          {/* Content Area */}
          <AnimatePresence mode="wait">
            {activeTab === "chat" ? (
              <motion.div
                key="chat"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl overflow-hidden"
              >
                {/* Chat Messages */}
                <div className="h-[500px] overflow-y-auto p-6 space-y-4">
                  {messages.map((msg, index) => (
                    <motion.div
                      key={index}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                    >
                      <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                        msg.role === "user"
                          ? "bg-gradient-to-r from-cyan-500 to-purple-500 text-white"
                          : "bg-slate-700/50 text-slate-200"
                      }`}>
                        {msg.role === "assistant" && (
                          <div className="flex items-center gap-2 mb-2 text-cyan-400">
                            <Sparkles className="w-4 h-4" />
                            <span className="text-xs font-medium">AI Coach</span>
                          </div>
                        )}
                        <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                      </div>
                    </motion.div>
                  ))}
                  
                  {isTyping && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="flex justify-start"
                    >
                      <div className="bg-slate-700/50 rounded-2xl px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="flex gap-1">
                            <span className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                            <span className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                            <span className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  )}
                  
                  <div ref={chatEndRef} />
                </div>

                {/* Chat Input */}
                <div className="border-t border-slate-700/50 p-4">
                  <div className="flex gap-3">
                    <input
                      type="text"
                      value={inputMessage}
                      onChange={(e) => setInputMessage(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
                      placeholder="Ask your AI coach anything..."
                      className="flex-1 bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 text-white placeholder-slate-400 focus:outline-none focus:border-cyan-500 transition-colors"
                    />
                    <button
                      onClick={sendMessage}
                      disabled={!inputMessage.trim() || isTyping}
                      className="px-4 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl hover:opacity-90 transition-opacity disabled:opacity-50"
                    >
                      <Send className="w-5 h-5" />
                    </button>
                  </div>
                  <p className="text-xs text-slate-500 mt-2">
                    Ask about study strategies, goal setting, time management, or motivation
                  </p>
                </div>
              </motion.div>
            ) : (
              <motion.div
                key="goals"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
              >
                {/* New Goal Button */}
                <div className="mb-6">
                  {!showNewGoalForm ? (
                    <button
                      onClick={() => setShowNewGoalForm(true)}
                      className="flex items-center gap-2 px-4 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl hover:opacity-90 transition-opacity"
                    >
                      <Plus className="w-5 h-5" />
                      Create New Goal
                    </button>
                  ) : (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6"
                    >
                      <h3 className="font-semibold mb-4">Create New Goal</h3>
                      <input
                        type="text"
                        value={newGoalTitle}
                        onChange={(e) => setNewGoalTitle(e.target.value)}
                        placeholder="Goal title..."
                        className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2 mb-3 text-white placeholder-slate-400 focus:outline-none focus:border-cyan-500"
                      />
                      <textarea
                        value={newGoalDescription}
                        onChange={(e) => setNewGoalDescription(e.target.value)}
                        placeholder="Description (optional)..."
                        rows={3}
                        className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2 mb-4 text-white placeholder-slate-400 focus:outline-none focus:border-cyan-500 resize-none"
                      />
                      <div className="flex gap-3">
                        <button
                          onClick={handleCreateGoal}
                          className="px-4 py-2 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-lg hover:opacity-90"
                        >
                          Create Goal
                        </button>
                        <button
                          onClick={() => setShowNewGoalForm(false)}
                          className="px-4 py-2 bg-slate-700 rounded-lg hover:bg-slate-600"
                        >
                          Cancel
                        </button>
                      </div>
                    </motion.div>
                  )}
                </div>

                {/* Goals List */}
                <div className="space-y-4">
                  {goals.map((goal) => (
                    <motion.div
                      key={goal.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6"
                    >
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <h3 className="text-lg font-semibold">{goal.title}</h3>
                            <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${getPriorityColor(goal.priority)}`}>
                              {goal.priority}
                            </span>
                          </div>
                          {goal.description && (
                            <p className="text-sm text-slate-400 mb-3">{goal.description}</p>
                          )}
                          
                          {/* Progress Bar */}
                          <div className="mb-4">
                            <div className="flex justify-between text-sm mb-1">
                              <span className="text-slate-400">Progress</span>
                              <span className="text-cyan-400 font-medium">{goal.progress_percentage}%</span>
                            </div>
                            <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                              <motion.div
                                initial={{ width: 0 }}
                                animate={{ width: `${goal.progress_percentage}%` }}
                                className="h-full bg-gradient-to-r from-cyan-500 to-purple-500"
                              />
                            </div>
                          </div>

                          {/* Milestones */}
                          {goal.milestones.length > 0 && (
                            <div className="space-y-2">
                              <p className="text-sm text-slate-400 mb-2">Milestones:</p>
                              {goal.milestones.map((milestone) => (
                                <button
                                  key={milestone.id}
                                  onClick={() => toggleMilestone(goal.id, milestone.id)}
                                  className="w-full flex items-center gap-3 p-2 rounded-lg hover:bg-slate-700/30 transition-colors text-left"
                                >
                                  {milestone.is_completed ? (
                                    <CheckCircle2 className="w-5 h-5 text-green-500 flex-shrink-0" />
                                  ) : (
                                    <Circle className="w-5 h-5 text-slate-500 flex-shrink-0" />
                                  )}
                                  <span className={`text-sm ${milestone.is_completed ? "text-slate-400 line-through" : "text-white"}`}>
                                    {milestone.title}
                                  </span>
                                </button>
                              ))}
                            </div>
                          )}
                        </div>

                        {goal.target_date && (
                          <div className="flex items-center gap-1 text-sm text-slate-400">
                            <Clock className="w-4 h-4" />
                            {new Date(goal.target_date).toLocaleDateString()}
                          </div>
                        )}
                      </div>
                    </motion.div>
                  ))}

                  {goals.length === 0 && !loadingGoals && (
                    <div className="text-center py-12">
                      <Target className="w-12 h-12 text-slate-600 mx-auto mb-4" />
                      <p className="text-slate-400">No goals yet. Create your first goal to get started!</p>
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

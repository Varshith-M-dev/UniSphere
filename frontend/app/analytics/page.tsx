"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { 
  BarChart3, 
  TrendingUp, 
  Clock, 
  Target,
  Award,
  BookOpen,
  Brain,
  Flame,
  FileText,
  Download,
  Calendar,
  ChevronDown,
  Users,
  MessageSquare
} from "lucide-react";

interface AnalyticsSummary {
  period_days: number;
  total_study_time: number;
  avg_daily_study: number;
  total_sections: number;
  total_quizzes: number;
  avg_quiz_score: number | null;
  ai_interactions: number;
  engagement_trend: { date: string; score: number }[];
  current_engagement: number;
}

interface StreakInfo {
  current_streak: number;
  longest_streak: number;
  last_activity: string | null;
}

interface TodayMetrics {
  date: string;
  study_time_minutes: number;
  sections_completed: number;
  quiz_attempts: number;
  quiz_avg_score: number | null;
  ai_interactions: number;
  messages_sent: number;
  engagement_score: number;
  progress_score: number;
}

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [streak, setStreak] = useState<StreakInfo | null>(null);
  const [todayMetrics, setTodayMetrics] = useState<TodayMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState(30);

  useEffect(() => {
    fetchAnalytics();
  }, [period]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      
      // Fetch summary, streak, and today's metrics in parallel
      const [summaryRes, streakRes, todayRes] = await Promise.all([
        fetch(`/api/analytics/me/summary?days=${period}`),
        fetch("/api/analytics/me/streak"),
        fetch("/api/analytics/me/today")
      ]);
      
      if (summaryRes.ok) {
        const data = await summaryRes.json();
        setSummary(data);
      }
      
      if (streakRes.ok) {
        const data = await streakRes.json();
        setStreak(data);
      }
      
      if (todayRes.ok) {
        const data = await todayRes.json();
        setTodayMetrics(data);
      }
    } catch (error) {
      console.error("Failed to fetch analytics:", error);
      // Mock data for demo
      setSummary({
        period_days: period,
        total_study_time: 1250,
        avg_daily_study: 42,
        total_sections: 48,
        total_quizzes: 12,
        avg_quiz_score: 85.5,
        ai_interactions: 67,
        engagement_trend: Array.from({ length: 30 }, (_, i) => ({
          date: new Date(Date.now() - (29 - i) * 24 * 60 * 60 * 1000).toISOString().split("T")[0],
          score: 40 + Math.random() * 50
        })),
        current_engagement: 78
      });
      
      setStreak({
        current_streak: 7,
        longest_streak: 15,
        last_activity: new Date().toISOString().split("T")[0]
      });
      
      setTodayMetrics({
        date: new Date().toISOString().split("T")[0],
        study_time_minutes: 45,
        sections_completed: 3,
        quiz_attempts: 1,
        quiz_avg_score: 90,
        ai_interactions: 5,
        messages_sent: 8,
        engagement_score: 72,
        progress_score: 45
      });
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (minutes: number) => {
    if (minutes < 60) return `${minutes}m`;
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`;
  };

  const getEngagementColor = (score: number) => {
    if (score >= 80) return "text-green-400";
    if (score >= 60) return "text-yellow-400";
    if (score >= 40) return "text-orange-400";
    return "text-red-400";
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a] flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a]">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-500 flex items-center justify-center">
                <BarChart3 className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold text-white">Analytics Dashboard</span>
            </Link>
          </div>
          
          {/* Period Selector */}
          <div className="flex items-center gap-2">
            {[7, 30, 90].map((days) => (
              <button
                key={days}
                onClick={() => setPeriod(days)}
                className={`px-3 py-1.5 rounded-lg text-sm transition-all ${
                  period === days
                    ? "bg-blue-500/30 text-blue-300 border border-blue-500/50"
                    : "bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10"
                }`}
              >
                {days}D
              </button>
            ))}
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Top Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {/* Streak */}
          <div className="bg-gradient-to-br from-orange-500/20 to-red-500/20 backdrop-blur-sm border border-orange-500/30 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-2">
              <Flame className="w-5 h-5 text-orange-400" />
              <span className="text-sm text-orange-300">Learning Streak</span>
            </div>
            <p className="text-3xl font-bold text-white">{streak?.current_streak || 0}</p>
            <p className="text-xs text-gray-400 mt-1">days in a row</p>
            {streak?.longest_streak && streak.longest_streak > (streak.current_streak || 0) && (
              <p className="text-xs text-orange-400 mt-2">Best: {streak.longest_streak} days</p>
            )}
          </div>
          
          {/* Total Study Time */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-2">
              <Clock className="w-5 h-5 text-blue-400" />
              <span className="text-sm text-gray-400">Study Time</span>
            </div>
            <p className="text-3xl font-bold text-white">
              {formatTime(summary?.total_study_time || 0)}
            </p>
            <p className="text-xs text-gray-400 mt-1">
              ~{formatTime(summary?.avg_daily_study || 0)}/day
            </p>
          </div>
          
          {/* Sections Completed */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-2">
              <BookOpen className="w-5 h-5 text-green-400" />
              <span className="text-sm text-gray-400">Sections</span>
            </div>
            <p className="text-3xl font-bold text-white">{summary?.total_sections || 0}</p>
            <p className="text-xs text-gray-400 mt-1">completed</p>
          </div>
          
          {/* Quiz Score */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-2">
              <Award className="w-5 h-5 text-purple-400" />
              <span className="text-sm text-gray-400">Quiz Average</span>
            </div>
            <p className="text-3xl font-bold text-white">
              {summary?.avg_quiz_score ? `${summary.avg_quiz_score.toFixed(0)}%` : "—"}
            </p>
            <p className="text-xs text-gray-400 mt-1">{summary?.total_quizzes || 0} attempts</p>
          </div>
        </div>

        {/* Engagement Chart + Today's Progress */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Engagement Trend Chart */}
          <div className="lg:col-span-2 bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-blue-400" />
                Engagement Trend
              </h3>
              <span className={`text-2xl font-bold ${getEngagementColor(summary?.current_engagement || 0)}`}>
                {summary?.current_engagement?.toFixed(0) || 0}%
              </span>
            </div>
            
            {/* Simple bar chart visualization */}
            <div className="flex items-end gap-1 h-32">
              {summary?.engagement_trend?.slice(-30).map((day, i) => (
                <div
                  key={i}
                  className="flex-1 bg-blue-500/30 rounded-t transition-all hover:bg-blue-500/50"
                  style={{ height: `${day.score}%` }}
                  title={`${day.date}: ${day.score.toFixed(0)}%`}
                />
              ))}
            </div>
            <div className="flex justify-between mt-2 text-xs text-gray-500">
              <span>{period} days ago</span>
              <span>Today</span>
            </div>
          </div>
          
          {/* Today's Progress */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
              <Calendar className="w-5 h-5 text-green-400" />
              Today
            </h3>
            
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-blue-400" />
                  <span className="text-gray-400">Study Time</span>
                </div>
                <span className="text-white font-medium">
                  {formatTime(todayMetrics?.study_time_minutes || 0)}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-green-400" />
                  <span className="text-gray-400">Sections</span>
                </div>
                <span className="text-white font-medium">
                  {todayMetrics?.sections_completed || 0}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Target className="w-4 h-4 text-purple-400" />
                  <span className="text-gray-400">Quizzes</span>
                </div>
                <span className="text-white font-medium">
                  {todayMetrics?.quiz_attempts || 0}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Brain className="w-4 h-4 text-cyan-400" />
                  <span className="text-gray-400">AI Queries</span>
                </div>
                <span className="text-white font-medium">
                  {todayMetrics?.ai_interactions || 0}
                </span>
              </div>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <MessageSquare className="w-4 h-4 text-yellow-400" />
                  <span className="text-gray-400">Messages</span>
                </div>
                <span className="text-white font-medium">
                  {todayMetrics?.messages_sent || 0}
                </span>
              </div>
              
              <div className="pt-4 border-t border-white/10">
                <div className="flex items-center justify-between">
                  <span className="text-gray-400">Engagement Score</span>
                  <span className={`text-xl font-bold ${getEngagementColor(todayMetrics?.engagement_score || 0)}`}>
                    {todayMetrics?.engagement_score?.toFixed(0) || 0}%
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* AI & Reports Section */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          {/* AI Usage */}
          <div className="bg-gradient-to-br from-cyan-500/10 to-blue-500/10 backdrop-blur-sm border border-cyan-500/20 rounded-xl p-6">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
              <Brain className="w-5 h-5 text-cyan-400" />
              AI Tutor Usage
            </h3>
            
            <div className="flex items-center justify-between mb-4">
              <div>
                <p className="text-4xl font-bold text-white">{summary?.ai_interactions || 0}</p>
                <p className="text-sm text-gray-400">total interactions</p>
              </div>
              <div className="w-16 h-16 rounded-full bg-cyan-500/20 flex items-center justify-center">
                <Brain className="w-8 h-8 text-cyan-400" />
              </div>
            </div>
            
            <p className="text-sm text-gray-400">
              You've used the AI tutor for explanations, summaries, and study assistance.
            </p>
          </div>
          
          {/* Generate Report */}
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
              <FileText className="w-5 h-5 text-purple-400" />
              Generate Report
            </h3>
            
            <p className="text-sm text-gray-400 mb-4">
              Download a detailed progress report for the selected period.
            </p>
            
            <div className="flex gap-2">
              <button className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-purple-500/20 border border-purple-500/30 rounded-lg text-purple-400 hover:bg-purple-500/30 transition-colors">
                <Download className="w-4 h-4" />
                PDF
              </button>
              <button className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-green-500/20 border border-green-500/30 rounded-lg text-green-400 hover:bg-green-500/30 transition-colors">
                <Download className="w-4 h-4" />
                CSV
              </button>
            </div>
          </div>
        </div>

        {/* Quick Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Link href="/learning" className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors">
            <BookOpen className="w-6 h-6 text-cyan-400 mb-2" />
            <p className="text-sm text-gray-400">Continue Learning</p>
            <p className="text-lg font-semibold text-white mt-1">View Courses →</p>
          </Link>
          
          <Link href="/coach" className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors">
            <Target className="w-6 h-6 text-purple-400 mb-2" />
            <p className="text-sm text-gray-400">Coaching Goals</p>
            <p className="text-lg font-semibold text-white mt-1">Track Progress →</p>
          </Link>
          
          <Link href="/research" className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors">
            <FileText className="w-6 h-6 text-green-400 mb-2" />
            <p className="text-sm text-gray-400">Research</p>
            <p className="text-lg font-semibold text-white mt-1">View Projects →</p>
          </Link>
          
          <Link href="/collaborate" className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors">
            <Users className="w-6 h-6 text-yellow-400 mb-2" />
            <p className="text-sm text-gray-400">Collaboration</p>
            <p className="text-lg font-semibold text-white mt-1">Join Rooms →</p>
          </Link>
        </div>
      </main>
    </div>
  );
}

"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { Navbar } from "@/components/landing/Navbar";
import { BookOpen, Clock, BarChart3, Search, Filter, ChevronRight } from "lucide-react";

interface Course {
  id: number;
  title: string;
  description: string;
  category: string;
  level: string;
  estimated_duration: number;
  is_enrolled: boolean;
  progress_percentage: number;
}

export default function LearningPage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedLevel, setSelectedLevel] = useState<string | null>(null);

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        // For demo, fetch directly from backend
        // In production, use API proxy route
        const res = await fetch("http://localhost:8000/learning/courses", {
          headers: {
            // Demo: In production, include auth token
            "Content-Type": "application/json",
          },
        });
        
        if (!res.ok) {
          // If auth required, show demo data
          throw new Error("Auth required");
        }
        
        const data = await res.json();
        setCourses(data);
      } catch (e) {
        // Use demo data for display
        setCourses([
          {
            id: 1,
            title: "Introduction to Artificial Intelligence",
            description: "A comprehensive introduction to AI concepts, machine learning fundamentals, and practical applications.",
            category: "Computer Science",
            level: "Beginner",
            estimated_duration: 480,
            is_enrolled: false,
            progress_percentage: 0,
          },
          {
            id: 2,
            title: "Python Programming Fundamentals",
            description: "Learn Python from scratch with hands-on exercises covering syntax, data structures, and OOP.",
            category: "Programming",
            level: "Beginner",
            estimated_duration: 600,
            is_enrolled: true,
            progress_percentage: 35,
          },
        ]);
      } finally {
        setLoading(false);
      }
    };

    fetchCourses();
  }, []);

  const filteredCourses = courses.filter((course) => {
    const matchesSearch = course.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         course.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesLevel = !selectedLevel || course.level === selectedLevel;
    return matchesSearch && matchesLevel;
  });

  const formatDuration = (minutes: number) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return hours > 0 ? `${hours}h ${mins}m` : `${mins}m`;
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
              Learning <span className="text-gradient">Center</span>
            </h1>
            <p className="text-slate-400">
              Explore courses and continue your learning journey
            </p>
          </motion.div>

          {/* Search and Filters */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="flex flex-col sm:flex-row gap-4 mb-8"
          >
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
              <input
                type="text"
                placeholder="Search courses..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-3 bg-slate-800/50 border border-slate-700 rounded-xl text-white placeholder-slate-400 focus:outline-none focus:border-cyan-500 transition-colors"
              />
            </div>
            
            <div className="flex gap-2">
              {["Beginner", "Intermediate", "Advanced"].map((level) => (
                <button
                  key={level}
                  onClick={() => setSelectedLevel(selectedLevel === level ? null : level)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    selectedLevel === level
                      ? "bg-cyan-500 text-white"
                      : "bg-slate-800/50 text-slate-300 hover:bg-slate-700"
                  }`}
                >
                  {level}
                </button>
              ))}
            </div>
          </motion.div>

          {/* Course Grid */}
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin" />
            </div>
          ) : (
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredCourses.map((course, index) => (
                <motion.div
                  key={course.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 + index * 0.05 }}
                >
                  <Link href={`/learning/${course.id}`}>
                    <div className="group bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6 hover:border-cyan-500/50 transition-all duration-300 h-full flex flex-col">
                      {/* Course Header */}
                      <div className="flex items-start justify-between mb-4">
                        <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20 flex items-center justify-center">
                          <BookOpen className="w-6 h-6 text-cyan-400" />
                        </div>
                        <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                          course.level === "Beginner" ? "bg-green-500/20 text-green-400" :
                          course.level === "Intermediate" ? "bg-yellow-500/20 text-yellow-400" :
                          "bg-red-500/20 text-red-400"
                        }`}>
                          {course.level}
                        </span>
                      </div>

                      {/* Course Info */}
                      <h3 className="text-lg font-semibold mb-2 group-hover:text-cyan-400 transition-colors">
                        {course.title}
                      </h3>
                      <p className="text-sm text-slate-400 mb-4 line-clamp-2 flex-grow">
                        {course.description}
                      </p>

                      {/* Course Meta */}
                      <div className="flex items-center gap-4 text-sm text-slate-500 mb-4">
                        <div className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          {formatDuration(course.estimated_duration)}
                        </div>
                        <div className="flex items-center gap-1">
                          <Filter className="w-4 h-4" />
                          {course.category}
                        </div>
                      </div>

                      {/* Progress Bar (if enrolled) */}
                      {course.is_enrolled && (
                        <div className="mb-4">
                          <div className="flex justify-between text-xs text-slate-400 mb-1">
                            <span>Progress</span>
                            <span>{course.progress_percentage}%</span>
                          </div>
                          <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-gradient-to-r from-cyan-500 to-purple-500 transition-all duration-300"
                              style={{ width: `${course.progress_percentage}%` }}
                            />
                          </div>
                        </div>
                      )}

                      {/* Action */}
                      <div className="flex items-center justify-between pt-4 border-t border-slate-700/50">
                        <span className={`text-sm font-medium ${
                          course.is_enrolled ? "text-cyan-400" : "text-slate-400"
                        }`}>
                          {course.is_enrolled ? "Continue Learning" : "View Course"}
                        </span>
                        <ChevronRight className="w-5 h-5 text-slate-500 group-hover:text-cyan-400 group-hover:translate-x-1 transition-all" />
                      </div>
                    </div>
                  </Link>
                </motion.div>
              ))}
            </div>
          )}

          {filteredCourses.length === 0 && !loading && (
            <div className="text-center py-20">
              <p className="text-slate-400">No courses found matching your criteria.</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Navbar } from "@/components/landing/Navbar";
import { 
  BookOpen, Clock, ChevronRight, ChevronDown, 
  CheckCircle2, Circle, Play, FileText, 
  ArrowLeft, GraduationCap
} from "lucide-react";

interface Section {
  id: number;
  title: string;
  content_type: string;
  order: number;
  estimated_duration: number;
  is_completed: boolean;
}

interface Chapter {
  id: number;
  title: string;
  description: string;
  order: number;
  sections: Section[];
}

interface Course {
  id: number;
  title: string;
  description: string;
  category: string;
  level: string;
  estimated_duration: number;
  is_enrolled: boolean;
  progress_percentage: number;
  chapters: Chapter[];
}

export default function CourseDetailPage() {
  const params = useParams();
  const router = useRouter();
  const courseId = params.courseId as string;
  
  const [course, setCourse] = useState<Course | null>(null);
  const [loading, setLoading] = useState(true);
  const [expandedChapters, setExpandedChapters] = useState<Set<number>>(new Set([1]));
  const [enrolling, setEnrolling] = useState(false);

  useEffect(() => {
    const fetchCourse = async () => {
      try {
        const res = await fetch(`http://localhost:8000/learning/courses/${courseId}`);
        if (!res.ok) throw new Error("Failed to fetch");
        const data = await res.json();
        setCourse(data);
      } catch (e) {
        // Demo data
        setCourse({
          id: parseInt(courseId),
          title: "Introduction to Artificial Intelligence",
          description: "A comprehensive introduction to AI concepts, machine learning fundamentals, and practical applications. Perfect for beginners looking to understand the AI landscape.",
          category: "Computer Science",
          level: "Beginner",
          estimated_duration: 480,
          is_enrolled: true,
          progress_percentage: 25,
          chapters: [
            {
              id: 1,
              title: "What is Artificial Intelligence?",
              description: "Understanding the fundamentals of AI",
              order: 1,
              sections: [
                { id: 1, title: "History of AI", content_type: "text", order: 1, estimated_duration: 15, is_completed: true },
                { id: 2, title: "Types of AI Systems", content_type: "text", order: 2, estimated_duration: 20, is_completed: true },
                { id: 3, title: "AI Ethics and Responsibility", content_type: "text", order: 3, estimated_duration: 25, is_completed: false },
              ],
            },
            {
              id: 2,
              title: "Machine Learning Basics",
              description: "Core ML concepts and algorithms",
              order: 2,
              sections: [
                { id: 4, title: "What is Machine Learning?", content_type: "text", order: 1, estimated_duration: 20, is_completed: false },
                { id: 5, title: "Common ML Algorithms", content_type: "text", order: 2, estimated_duration: 30, is_completed: false },
              ],
            },
            {
              id: 3,
              title: "Neural Networks",
              description: "Deep learning fundamentals",
              order: 3,
              sections: [
                { id: 6, title: "Introduction to Neural Networks", content_type: "text", order: 1, estimated_duration: 25, is_completed: false },
              ],
            },
          ],
        });
      } finally {
        setLoading(false);
      }
    };

    fetchCourse();
  }, [courseId]);

  const toggleChapter = (chapterId: number) => {
    const newExpanded = new Set(expandedChapters);
    if (newExpanded.has(chapterId)) {
      newExpanded.delete(chapterId);
    } else {
      newExpanded.add(chapterId);
    }
    setExpandedChapters(newExpanded);
  };

  const handleEnroll = async () => {
    setEnrolling(true);
    try {
      // In production, call API
      await new Promise((resolve) => setTimeout(resolve, 1000));
      if (course) {
        setCourse({ ...course, is_enrolled: true });
      }
    } finally {
      setEnrolling(false);
    }
  };

  const getContentIcon = (contentType: string) => {
    switch (contentType) {
      case "video":
        return <Play className="w-4 h-4" />;
      case "quiz":
        return <GraduationCap className="w-4 h-4" />;
      default:
        return <FileText className="w-4 h-4" />;
    }
  };

  const totalSections = course?.chapters.reduce((sum, ch) => sum + ch.sections.length, 0) || 0;
  const completedSections = course?.chapters.reduce(
    (sum, ch) => sum + ch.sections.filter((s) => s.is_completed).length, 0
  ) || 0;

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

  if (!course) {
    return (
      <div className="min-h-screen bg-slate-900 text-white">
        <Navbar />
        <div className="flex flex-col items-center justify-center pt-32">
          <p className="text-slate-400 mb-4">Course not found</p>
          <Link href="/learning" className="text-cyan-400 hover:underline">
            Back to courses
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <Navbar />
      
      <main className="pt-24 pb-12 px-6">
        <div className="max-w-7xl mx-auto">
          {/* Back Button */}
          <Link 
            href="/learning"
            className="inline-flex items-center gap-2 text-slate-400 hover:text-white mb-6 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to courses
          </Link>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Main Content */}
            <div className="lg:col-span-2">
              {/* Course Header */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6 mb-6"
              >
                <div className="flex items-start gap-4 mb-4">
                  <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20 flex items-center justify-center flex-shrink-0">
                    <BookOpen className="w-8 h-8 text-cyan-400" />
                  </div>
                  <div>
                    <h1 className="text-2xl font-bold mb-2">{course.title}</h1>
                    <div className="flex flex-wrap gap-3 text-sm">
                      <span className={`px-3 py-1 rounded-full ${
                        course.level === "Beginner" ? "bg-green-500/20 text-green-400" :
                        course.level === "Intermediate" ? "bg-yellow-500/20 text-yellow-400" :
                        "bg-red-500/20 text-red-400"
                      }`}>
                        {course.level}
                      </span>
                      <span className="flex items-center gap-1 text-slate-400">
                        <Clock className="w-4 h-4" />
                        {Math.floor(course.estimated_duration / 60)}h {course.estimated_duration % 60}m
                      </span>
                    </div>
                  </div>
                </div>
                
                <p className="text-slate-300 mb-4">{course.description}</p>

                {course.is_enrolled ? (
                  <div>
                    <div className="flex justify-between text-sm text-slate-400 mb-2">
                      <span>Progress: {completedSections} / {totalSections} sections</span>
                      <span>{course.progress_percentage}%</span>
                    </div>
                    <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-cyan-500 to-purple-500 transition-all duration-300"
                        style={{ width: `${course.progress_percentage}%` }}
                      />
                    </div>
                  </div>
                ) : (
                  <button
                    onClick={handleEnroll}
                    disabled={enrolling}
                    className="w-full sm:w-auto px-6 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
                  >
                    {enrolling ? "Enrolling..." : "Enroll Now"}
                  </button>
                )}
              </motion.div>

              {/* Table of Contents */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
              >
                <h2 className="text-xl font-semibold mb-4">Course Content</h2>
                
                <div className="space-y-3">
                  {course.chapters.map((chapter, chapterIndex) => (
                    <div
                      key={chapter.id}
                      className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-xl overflow-hidden"
                    >
                      {/* Chapter Header */}
                      <button
                        onClick={() => toggleChapter(chapter.id)}
                        className="w-full flex items-center justify-between p-4 hover:bg-slate-700/30 transition-colors"
                      >
                        <div className="flex items-center gap-3">
                          <span className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center text-sm font-medium">
                            {chapter.order}
                          </span>
                          <div className="text-left">
                            <h3 className="font-medium">{chapter.title}</h3>
                            <p className="text-sm text-slate-400">
                              {chapter.sections.length} sections • 
                              {chapter.sections.filter(s => s.is_completed).length} completed
                            </p>
                          </div>
                        </div>
                        <ChevronDown className={`w-5 h-5 text-slate-400 transition-transform ${
                          expandedChapters.has(chapter.id) ? "rotate-180" : ""
                        }`} />
                      </button>

                      {/* Chapter Sections */}
                      {expandedChapters.has(chapter.id) && (
                        <div className="border-t border-slate-700/50">
                          {chapter.sections.map((section) => (
                            <Link
                              key={section.id}
                              href={course.is_enrolled 
                                ? `/learning/${courseId}/${section.id}`
                                : "#"
                              }
                              className={`flex items-center gap-3 p-4 hover:bg-slate-700/30 transition-colors ${
                                !course.is_enrolled ? "cursor-not-allowed opacity-50" : ""
                              }`}
                              onClick={(e) => {
                                if (!course.is_enrolled) e.preventDefault();
                              }}
                            >
                              {section.is_completed ? (
                                <CheckCircle2 className="w-5 h-5 text-green-500 flex-shrink-0" />
                              ) : (
                                <Circle className="w-5 h-5 text-slate-500 flex-shrink-0" />
                              )}
                              <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2">
                                  {getContentIcon(section.content_type)}
                                  <span className={section.is_completed ? "text-slate-400" : "text-white"}>
                                    {section.title}
                                  </span>
                                </div>
                              </div>
                              <span className="text-sm text-slate-500">
                                {section.estimated_duration}m
                              </span>
                              {course.is_enrolled && (
                                <ChevronRight className="w-4 h-4 text-slate-500" />
                              )}
                            </Link>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </motion.div>
            </div>

            {/* Sidebar */}
            <div className="lg:col-span-1">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="sticky top-28 bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6"
              >
                <h3 className="font-semibold mb-4">Course Details</h3>
                
                <div className="space-y-4 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Category</span>
                    <span>{course.category}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Level</span>
                    <span>{course.level}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Duration</span>
                    <span>{Math.floor(course.estimated_duration / 60)}h {course.estimated_duration % 60}m</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Chapters</span>
                    <span>{course.chapters.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Sections</span>
                    <span>{totalSections}</span>
                  </div>
                </div>

                {course.is_enrolled && (
                  <div className="mt-6 pt-6 border-t border-slate-700">
                    <Link
                      href={`/learning/${courseId}/${course.chapters[0]?.sections[0]?.id || 1}`}
                      className="block w-full px-4 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl text-center font-semibold hover:opacity-90 transition-opacity"
                    >
                      Continue Learning
                    </Link>
                  </div>
                )}
              </motion.div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

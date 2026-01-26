"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Navbar } from "@/components/landing/Navbar";
import { 
  ChevronLeft, ChevronRight, BookOpen, CheckCircle2, 
  Lightbulb, MessageSquare, Save, Clock, GraduationCap
} from "lucide-react";
import ReactMarkdown from "react-markdown";

interface Section {
  id: number;
  title: string;
  content_type: string;
  content_text: string;
  ai_summary: string;
  estimated_duration: number;
  is_completed: boolean;
  progress_percentage: number;
  user_notes: string;
}

export default function SectionPage() {
  const params = useParams();
  const router = useRouter();
  const courseId = params.courseId as string;
  const sectionId = params.sectionId as string;

  const [section, setSection] = useState<Section | null>(null);
  const [loading, setLoading] = useState(true);
  const [notes, setNotes] = useState("");
  const [savingNotes, setSavingNotes] = useState(false);
  const [showAISummary, setShowAISummary] = useState(false);
  const [aiExplanation, setAiExplanation] = useState("");
  const [loadingExplanation, setLoadingExplanation] = useState(false);
  const [explanationLevel, setExplanationLevel] = useState<"simple" | "technical" | "examples">("simple");

  useEffect(() => {
    const fetchSection = async () => {
      try {
        const res = await fetch(`http://localhost:8000/learning/courses/${courseId}/sections/${sectionId}`);
        if (!res.ok) throw new Error("Failed to fetch");
        const data = await res.json();
        setSection(data);
        setNotes(data.user_notes || "");
      } catch (e) {
        // Demo data
        setSection({
          id: parseInt(sectionId),
          title: "History of AI",
          content_type: "text",
          content_text: `# History of Artificial Intelligence

## The Birth of AI (1950s)

The field of Artificial Intelligence was formally founded in 1956 at the Dartmouth Conference, where John McCarthy coined the term "Artificial Intelligence." The early pioneers believed that machine intelligence was achievable within a generation.

### Key Milestones:
- **1950**: Alan Turing proposes the Turing Test
- **1956**: Dartmouth Conference - AI is born
- **1957**: Frank Rosenblatt creates the Perceptron
- **1966**: ELIZA, the first chatbot, is created

## The AI Winters (1970s-1990s)

The field experienced periods of reduced funding and interest known as "AI Winters" when early promises failed to materialize.

### First AI Winter (1974-1980)
- Critiques of neural network research
- Reduced government funding
- Disappointment with expert systems

### Second AI Winter (1987-1993)
- Collapse of the LISP machine market
- Desktop computers became more powerful
- Expert systems proved difficult to maintain

## The Modern Era (2010s-Present)

Deep learning breakthroughs, massive datasets, and powerful GPUs have led to an AI renaissance with practical applications in:

- **Computer Vision**: Image recognition, autonomous vehicles
- **Natural Language Processing**: Translation, chatbots, content generation
- **Healthcare**: Diagnosis, drug discovery
- **Finance**: Fraud detection, algorithmic trading

> "The development of full artificial intelligence could spell the end of the human race." - Stephen Hawking

## Key Takeaways

1. AI has gone through cycles of hype and disappointment
2. Recent advances in deep learning have renewed interest
3. Modern AI is increasingly integrated into everyday life
4. Ethical considerations are becoming more important
`,
          ai_summary: "Overview of AI history from the 1956 Dartmouth Conference to modern deep learning era, including the AI winters and current applications.",
          estimated_duration: 15,
          is_completed: false,
          progress_percentage: 0,
          user_notes: "",
        });
      } finally {
        setLoading(false);
      }
    };

    fetchSection();
  }, [courseId, sectionId]);

  const handleSaveNotes = async () => {
    setSavingNotes(true);
    try {
      // In production, call API
      await new Promise((resolve) => setTimeout(resolve, 500));
      // Notes saved
    } finally {
      setSavingNotes(false);
    }
  };

  const handleMarkComplete = async () => {
    try {
      // In production, call API
      if (section) {
        setSection({ ...section, is_completed: true, progress_percentage: 100 });
      }
    } catch (e) {
      console.error("Failed to mark complete", e);
    }
  };

  const handleGetExplanation = async () => {
    setLoadingExplanation(true);
    try {
      // In production, call AI API
      await new Promise((resolve) => setTimeout(resolve, 1500));
      
      const explanations = {
        simple: "AI history can be thought of as having three main phases: early enthusiasm (1950s-1970s), periods of disappointment called 'AI Winters' (1970s-1990s), and the modern deep learning revolution (2010s-present). Today's AI, powered by neural networks and big data, is transforming many industries.",
        technical: "The computational foundations of AI evolved from symbolic AI (rule-based expert systems, GOFAI) to connectionist approaches (neural networks, deep learning). The resurgence began with breakthrough papers like AlexNet (2012), which demonstrated the power of deep convolutional networks trained on GPUs. Modern architectures like Transformers (2017) have enabled large language models and revolutionary NLP capabilities.",
        examples: "Think of early AI like a student following a rulebook exactly - it could play chess by evaluating positions but couldn't recognize a cat in a photo. Modern AI is more like a student who learns from examples - show it millions of cat photos, and it learns what makes a cat a cat. That's why your phone can now identify objects in photos, and ChatGPT can have conversations!",
      };
      
      setAiExplanation(explanations[explanationLevel]);
    } finally {
      setLoadingExplanation(false);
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

  if (!section) {
    return (
      <div className="min-h-screen bg-slate-900 text-white">
        <Navbar />
        <div className="flex flex-col items-center justify-center pt-32">
          <p className="text-slate-400 mb-4">Section not found</p>
          <Link href={`/learning/${courseId}`} className="text-cyan-400 hover:underline">
            Back to course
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
          <div className="grid lg:grid-cols-4 gap-8">
            {/* Main Content */}
            <div className="lg:col-span-3">
              {/* Navigation */}
              <div className="flex items-center justify-between mb-6">
                <Link 
                  href={`/learning/${courseId}`}
                  className="inline-flex items-center gap-2 text-slate-400 hover:text-white transition-colors"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Back to course
                </Link>
                
                <div className="flex items-center gap-2">
                  <button className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 transition-colors disabled:opacity-50">
                    <ChevronLeft className="w-5 h-5" />
                  </button>
                  <button className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 transition-colors">
                    <ChevronRight className="w-5 h-5" />
                  </button>
                </div>
              </div>

              {/* Section Header */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6 mb-6"
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20 flex items-center justify-center">
                      <BookOpen className="w-6 h-6 text-cyan-400" />
                    </div>
                    <div>
                      <h1 className="text-xl font-bold">{section.title}</h1>
                      <div className="flex items-center gap-3 text-sm text-slate-400">
                        <span className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          {section.estimated_duration} min
                        </span>
                        {section.is_completed && (
                          <span className="flex items-center gap-1 text-green-400">
                            <CheckCircle2 className="w-4 h-4" />
                            Completed
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  {!section.is_completed && (
                    <button
                      onClick={handleMarkComplete}
                      className="px-4 py-2 bg-green-500/20 text-green-400 rounded-lg hover:bg-green-500/30 transition-colors"
                    >
                      Mark Complete
                    </button>
                  )}
                </div>

                {/* AI Summary Toggle */}
                {section.ai_summary && (
                  <div className="mt-4 pt-4 border-t border-slate-700">
                    <button
                      onClick={() => setShowAISummary(!showAISummary)}
                      className="flex items-center gap-2 text-sm text-cyan-400 hover:text-cyan-300 transition-colors"
                    >
                      <Lightbulb className="w-4 h-4" />
                      {showAISummary ? "Hide AI Summary" : "Show AI Summary"}
                    </button>
                    {showAISummary && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        className="mt-3 p-4 bg-cyan-500/10 border border-cyan-500/20 rounded-xl text-sm text-slate-300"
                      >
                        <span className="text-cyan-400 font-medium">AI Summary: </span>
                        {section.ai_summary}
                      </motion.div>
                    )}
                  </div>
                )}
              </motion.div>

              {/* Content */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
                className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-8"
              >
                <article className="prose prose-invert prose-cyan max-w-none prose-headings:text-white prose-p:text-slate-300 prose-strong:text-white prose-blockquote:border-cyan-500 prose-blockquote:text-slate-400">
                  <ReactMarkdown>{section.content_text}</ReactMarkdown>
                </article>
              </motion.div>

              {/* AI Tutor Section */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="mt-6 bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6"
              >
                <h3 className="font-semibold mb-4 flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-cyan-400" />
                  AI Tutor - Get Explanation
                </h3>
                
                <div className="flex gap-2 mb-4">
                  {(["simple", "technical", "examples"] as const).map((level) => (
                    <button
                      key={level}
                      onClick={() => setExplanationLevel(level)}
                      className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors ${
                        explanationLevel === level
                          ? "bg-cyan-500 text-white"
                          : "bg-slate-700 text-slate-300 hover:bg-slate-600"
                      }`}
                    >
                      {level}
                    </button>
                  ))}
                </div>

                <button
                  onClick={handleGetExplanation}
                  disabled={loadingExplanation}
                  className="px-4 py-2 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
                >
                  {loadingExplanation ? "Generating..." : "Explain This Content"}
                </button>

                {aiExplanation && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-4 p-4 bg-slate-700/30 border border-slate-600/50 rounded-xl"
                  >
                    <div className="flex items-center gap-2 text-sm text-cyan-400 mb-2">
                      <span className="px-2 py-0.5 bg-cyan-500/20 rounded capitalize">{explanationLevel}</span>
                      Explanation
                    </div>
                    <p className="text-slate-300">{aiExplanation}</p>
                  </motion.div>
                )}
              </motion.div>
            </div>

            {/* Sidebar */}
            <div className="lg:col-span-1">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                className="sticky top-28 space-y-6"
              >
                {/* Notes */}
                <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <Save className="w-5 h-5 text-cyan-400" />
                    My Notes
                  </h3>
                  
                  <textarea
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Take notes while learning..."
                    className="w-full h-40 p-3 bg-slate-700/50 border border-slate-600 rounded-xl text-sm text-white placeholder-slate-500 resize-none focus:outline-none focus:border-cyan-500 transition-colors"
                  />
                  
                  <button
                    onClick={handleSaveNotes}
                    disabled={savingNotes}
                    className="mt-3 w-full px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                  >
                    {savingNotes ? "Saving..." : "Save Notes"}
                  </button>
                </div>

                {/* Quiz Link */}
                <div className="bg-slate-800/30 backdrop-blur-sm border border-slate-700/50 rounded-2xl p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <GraduationCap className="w-5 h-5 text-purple-400" />
                    Section Quiz
                  </h3>
                  <p className="text-sm text-slate-400 mb-4">
                    Test your understanding of this section.
                  </p>
                  <Link
                    href={`/quiz/${sectionId}`}
                    className="block w-full px-4 py-2 bg-purple-500/20 text-purple-400 rounded-lg text-center text-sm font-medium hover:bg-purple-500/30 transition-colors"
                  >
                    Take Quiz
                  </Link>
                </div>
              </motion.div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

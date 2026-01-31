"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { 
  Beaker, 
  Plus, 
  FileText, 
  BookOpen, 
  Quote, 
  ChevronRight,
  Search,
  Filter,
  Clock,
  CheckCircle,
  AlertCircle
} from "lucide-react";

interface ResearchProject {
  id: number;
  title: string;
  description?: string;
  status: string;
  field?: string;
  keywords?: string[];
  document_count: number;
  citation_count: number;
  created_at: string;
  updated_at: string;
}

const statusColors: Record<string, { bg: string; text: string; icon: React.ReactNode }> = {
  planning: { bg: "bg-blue-500/20", text: "text-blue-400", icon: <Clock className="w-3 h-3" /> },
  literature_review: { bg: "bg-purple-500/20", text: "text-purple-400", icon: <BookOpen className="w-3 h-3" /> },
  data_collection: { bg: "bg-yellow-500/20", text: "text-yellow-400", icon: <Search className="w-3 h-3" /> },
  analysis: { bg: "bg-orange-500/20", text: "text-orange-400", icon: <Beaker className="w-3 h-3" /> },
  writing: { bg: "bg-cyan-500/20", text: "text-cyan-400", icon: <FileText className="w-3 h-3" /> },
  review: { bg: "bg-pink-500/20", text: "text-pink-400", icon: <AlertCircle className="w-3 h-3" /> },
  completed: { bg: "bg-green-500/20", text: "text-green-400", icon: <CheckCircle className="w-3 h-3" /> },
  on_hold: { bg: "bg-gray-500/20", text: "text-gray-400", icon: <Clock className="w-3 h-3" /> },
};

export default function ResearchPage() {
  const [projects, setProjects] = useState<ResearchProject[]>([]);
  const [loading, setLoading] = useState(true);
  const [showNewProject, setShowNewProject] = useState(false);
  const [filterStatus, setFilterStatus] = useState<string>("all");
  
  // New project form state
  const [newTitle, setNewTitle] = useState("");
  const [newDescription, setNewDescription] = useState("");
  const [newField, setNewField] = useState("");
  const [newKeywords, setNewKeywords] = useState("");

  useEffect(() => {
    fetchProjects();
  }, [filterStatus]);

  const fetchProjects = async () => {
    try {
      setLoading(true);
      const statusParam = filterStatus !== "all" ? `?status=${filterStatus}` : "";
      const res = await fetch(`/api/research/projects${statusParam}`);
      if (res.ok) {
        const data = await res.json();
        setProjects(data);
      }
    } catch (error) {
      console.error("Failed to fetch projects:", error);
      // Use mock data for demo
      setProjects([
        {
          id: 1,
          title: "AI in Education: A Systematic Review",
          description: "Exploring the impact of AI technologies on learning outcomes",
          status: "literature_review",
          field: "Education Technology",
          keywords: ["AI", "education", "machine learning"],
          document_count: 12,
          citation_count: 8,
          created_at: "2024-01-15T10:00:00Z",
          updated_at: "2024-01-26T14:30:00Z"
        },
        {
          id: 2,
          title: "Remote Learning Effectiveness Study",
          description: "Comparing outcomes of remote vs in-person learning",
          status: "data_collection",
          field: "Education",
          keywords: ["remote learning", "online education", "student outcomes"],
          document_count: 8,
          citation_count: 15,
          created_at: "2024-01-10T09:00:00Z",
          updated_at: "2024-01-25T16:00:00Z"
        },
        {
          id: 3,
          title: "LLM Applications in Academic Writing",
          description: "Investigating how LLMs can assist research writing",
          status: "writing",
          field: "Computer Science",
          keywords: ["LLM", "academic writing", "NLP"],
          document_count: 6,
          citation_count: 22,
          created_at: "2024-01-05T11:00:00Z",
          updated_at: "2024-01-24T12:00:00Z"
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const createProject = async () => {
    if (!newTitle.trim()) return;
    
    try {
      const res = await fetch("/api/research/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: newTitle,
          description: newDescription,
          field: newField,
          keywords: newKeywords.split(",").map(k => k.trim()).filter(k => k)
        })
      });
      
      if (res.ok) {
        setShowNewProject(false);
        setNewTitle("");
        setNewDescription("");
        setNewField("");
        setNewKeywords("");
        fetchProjects();
      }
    } catch (error) {
      console.error("Failed to create project:", error);
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric"
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a]">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-blue-500 flex items-center justify-center">
                <Beaker className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold text-white">Research Workspace</span>
            </Link>
          </div>
          
          <button
            onClick={() => setShowNewProject(true)}
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity"
          >
            <Plus className="w-4 h-4" />
            New Project
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
                <Beaker className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">{projects.length}</p>
                <p className="text-sm text-gray-400">Projects</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                <FileText className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {projects.reduce((sum, p) => sum + p.document_count, 0)}
                </p>
                <p className="text-sm text-gray-400">Documents</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-cyan-500/20 flex items-center justify-center">
                <Quote className="w-5 h-5 text-cyan-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {projects.reduce((sum, p) => sum + p.citation_count, 0)}
                </p>
                <p className="text-sm text-gray-400">Citations</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                <CheckCircle className="w-5 h-5 text-green-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {projects.filter(p => p.status === "completed").length}
                </p>
                <p className="text-sm text-gray-400">Completed</p>
              </div>
            </div>
          </div>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-4 mb-6">
          <div className="flex items-center gap-2 text-gray-400">
            <Filter className="w-4 h-4" />
            <span className="text-sm">Filter:</span>
          </div>
          <div className="flex gap-2">
            {["all", "planning", "literature_review", "writing", "completed"].map((status) => (
              <button
                key={status}
                onClick={() => setFilterStatus(status)}
                className={`px-3 py-1 rounded-full text-sm transition-all ${
                  filterStatus === status
                    ? "bg-purple-500/30 text-purple-300 border border-purple-500/50"
                    : "bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10"
                }`}
              >
                {status.replace("_", " ").charAt(0).toUpperCase() + status.slice(1).replace("_", " ")}
              </button>
            ))}
          </div>
        </div>

        {/* Projects Grid */}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="w-8 h-8 border-2 border-purple-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects.map((project) => (
              <Link
                key={project.id}
                href={`/research/${project.id}`}
                className="group bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6 hover:bg-white/10 hover:border-purple-500/30 transition-all"
              >
                {/* Status Badge */}
                <div className="flex items-center justify-between mb-4">
                  <div className={`flex items-center gap-1.5 px-2 py-1 rounded-full ${statusColors[project.status]?.bg || "bg-gray-500/20"} ${statusColors[project.status]?.text || "text-gray-400"}`}>
                    {statusColors[project.status]?.icon}
                    <span className="text-xs font-medium capitalize">
                      {project.status.replace("_", " ")}
                    </span>
                  </div>
                  <ChevronRight className="w-4 h-4 text-gray-500 group-hover:text-purple-400 transition-colors" />
                </div>
                
                {/* Title & Description */}
                <h3 className="text-lg font-semibold text-white mb-2 line-clamp-2">
                  {project.title}
                </h3>
                {project.description && (
                  <p className="text-sm text-gray-400 mb-4 line-clamp-2">
                    {project.description}
                  </p>
                )}
                
                {/* Field & Keywords */}
                {project.field && (
                  <p className="text-xs text-purple-400 mb-2">{project.field}</p>
                )}
                {project.keywords && project.keywords.length > 0 && (
                  <div className="flex flex-wrap gap-1 mb-4">
                    {project.keywords.slice(0, 3).map((keyword, i) => (
                      <span key={i} className="px-2 py-0.5 bg-white/5 text-gray-400 text-xs rounded">
                        {keyword}
                      </span>
                    ))}
                    {project.keywords.length > 3 && (
                      <span className="px-2 py-0.5 text-gray-500 text-xs">
                        +{project.keywords.length - 3}
                      </span>
                    )}
                  </div>
                )}
                
                {/* Stats */}
                <div className="flex items-center gap-4 text-sm text-gray-500">
                  <div className="flex items-center gap-1">
                    <FileText className="w-3.5 h-3.5" />
                    <span>{project.document_count} docs</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Quote className="w-3.5 h-3.5" />
                    <span>{project.citation_count} citations</span>
                  </div>
                </div>
                
                {/* Date */}
                <div className="mt-4 pt-4 border-t border-white/5 text-xs text-gray-500">
                  Updated {formatDate(project.updated_at)}
                </div>
              </Link>
            ))}
            
            {/* New Project Card */}
            <button
              onClick={() => setShowNewProject(true)}
              className="flex flex-col items-center justify-center gap-3 bg-white/5 backdrop-blur-sm border border-dashed border-white/20 rounded-xl p-6 hover:bg-white/10 hover:border-purple-500/30 transition-all min-h-[250px]"
            >
              <div className="w-12 h-12 rounded-full bg-purple-500/20 flex items-center justify-center">
                <Plus className="w-6 h-6 text-purple-400" />
              </div>
              <span className="text-gray-400">Create New Project</span>
            </button>
          </div>
        )}
      </main>

      {/* New Project Modal */}
      {showNewProject && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#1a1a2e] border border-white/10 rounded-xl p-6 w-full max-w-lg mx-4">
            <h2 className="text-xl font-bold text-white mb-6">Create Research Project</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Project Title *</label>
                <input
                  type="text"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="e.g., Impact of AI on Education"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Description</label>
                <textarea
                  value={newDescription}
                  onChange={(e) => setNewDescription(e.target.value)}
                  placeholder="Brief description of your research..."
                  rows={3}
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50 resize-none"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Field/Discipline</label>
                <input
                  type="text"
                  value={newField}
                  onChange={(e) => setNewField(e.target.value)}
                  placeholder="e.g., Computer Science, Education"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Keywords (comma separated)</label>
                <input
                  type="text"
                  value={newKeywords}
                  onChange={(e) => setNewKeywords(e.target.value)}
                  placeholder="e.g., AI, machine learning, education"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
            </div>
            
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowNewProject(false)}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={createProject}
                disabled={!newTitle.trim()}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Create Project
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

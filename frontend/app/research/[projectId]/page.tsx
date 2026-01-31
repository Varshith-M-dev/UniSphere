"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { 
  ArrowLeft,
  FileText, 
  BookOpen, 
  Quote,
  Plus,
  Upload,
  Brain,
  Lightbulb,
  FileEdit,
  Trash2,
  RefreshCw,
  Check,
  X,
  ChevronDown
} from "lucide-react";

interface Document {
  id: number;
  title: string;
  type: string;
  is_processed: boolean;
  authors?: string[];
  year?: number;
  ai_summary?: string;
  key_findings?: string[];
  themes?: string[];
}

interface Citation {
  id: number;
  key: string;
  title: string;
  authors?: string[];
  year?: number;
}

interface Draft {
  id: number;
  title: string;
  version: number;
}

interface Project {
  id: number;
  title: string;
  description?: string;
  abstract?: string;
  status: string;
  research_type?: string;
  field?: string;
  keywords?: string[];
  research_questions?: string[];
  hypotheses?: string[];
  methodology?: string;
  documents: Document[];
  citations: Citation[];
  drafts: Draft[];
}

export default function ProjectDetailPage() {
  const params = useParams();
  const projectId = params.projectId;
  
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"overview" | "documents" | "citations" | "writing">("overview");
  
  // Document modal
  const [showAddDoc, setShowAddDoc] = useState(false);
  const [docTitle, setDocTitle] = useState("");
  const [docContent, setDocContent] = useState("");
  const [docAuthors, setDocAuthors] = useState("");
  const [docYear, setDocYear] = useState("");
  
  // Citation modal
  const [showAddCitation, setShowAddCitation] = useState(false);
  const [citAuthors, setCitAuthors] = useState("");
  const [citTitle, setCitTitle] = useState("");
  const [citYear, setCitYear] = useState("");
  const [citJournal, setCitJournal] = useState("");
  
  // Research question modal
  const [showAddQuestion, setShowAddQuestion] = useState(false);
  const [newQuestion, setNewQuestion] = useState("");
  
  // Literature review generation
  const [generatingReview, setGeneratingReview] = useState(false);
  const [literatureReview, setLiteratureReview] = useState("");

  useEffect(() => {
    fetchProject();
  }, [projectId]);

  const fetchProject = async () => {
    try {
      setLoading(true);
      const res = await fetch(`/api/research/projects/${projectId}`);
      if (res.ok) {
        const data = await res.json();
        setProject(data);
      }
    } catch (error) {
      console.error("Failed to fetch project:", error);
      // Mock data for demo
      setProject({
        id: Number(projectId),
        title: "AI in Education: A Systematic Review",
        description: "Exploring the impact of AI technologies on learning outcomes across different educational settings.",
        status: "literature_review",
        field: "Education Technology",
        keywords: ["AI", "education", "machine learning", "personalized learning"],
        research_questions: [
          "How does AI-powered tutoring impact student performance?",
          "What are the ethical considerations of AI in education?"
        ],
        documents: [
          { id: 1, title: "AI-Driven Personalization in MOOCs", type: "paper", is_processed: true, authors: ["Smith, J.", "Doe, A."], year: 2023 },
          { id: 2, title: "Machine Learning for Adaptive Assessment", type: "paper", is_processed: true, authors: ["Johnson, M."], year: 2022 },
          { id: 3, title: "Ethical Frameworks for EdTech AI", type: "paper", is_processed: false, authors: ["Williams, R.", "Brown, K."], year: 2024 }
        ],
        citations: [
          { id: 1, key: "smith2023", title: "AI-Driven Personalization in MOOCs", authors: ["Smith, J.", "Doe, A."], year: 2023 },
          { id: 2, key: "johnson2022", title: "Machine Learning for Adaptive Assessment", authors: ["Johnson, M."], year: 2022 }
        ],
        drafts: [
          { id: 1, title: "First Draft", version: 1 }
        ]
      });
    } finally {
      setLoading(false);
    }
  };

  const addDocument = async () => {
    if (!docTitle.trim()) return;
    
    try {
      await fetch(`/api/research/projects/${projectId}/documents`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: docTitle,
          document_type: "paper",
          content: docContent,
          authors: docAuthors.split(",").map(a => a.trim()).filter(a => a),
          year: docYear ? parseInt(docYear) : null
        })
      });
      
      setShowAddDoc(false);
      setDocTitle("");
      setDocContent("");
      setDocAuthors("");
      setDocYear("");
      fetchProject();
    } catch (error) {
      console.error("Failed to add document:", error);
    }
  };

  const analyzeDocument = async (docId: number) => {
    try {
      await fetch(`/api/research/documents/${docId}/analyze`, {
        method: "POST"
      });
      fetchProject();
    } catch (error) {
      console.error("Failed to analyze document:", error);
    }
  };

  const addCitation = async () => {
    if (!citTitle.trim() || !citAuthors.trim()) return;
    
    try {
      await fetch(`/api/research/projects/${projectId}/citations`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          authors: citAuthors.split(",").map(a => a.trim()).filter(a => a),
          title: citTitle,
          year: citYear ? parseInt(citYear) : null,
          journal: citJournal || null
        })
      });
      
      setShowAddCitation(false);
      setCitAuthors("");
      setCitTitle("");
      setCitYear("");
      setCitJournal("");
      fetchProject();
    } catch (error) {
      console.error("Failed to add citation:", error);
    }
  };

  const addResearchQuestion = async () => {
    if (!newQuestion.trim()) return;
    
    try {
      await fetch(`/api/research/projects/${projectId}/research-questions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: newQuestion })
      });
      
      setShowAddQuestion(false);
      setNewQuestion("");
      fetchProject();
    } catch (error) {
      console.error("Failed to add question:", error);
    }
  };

  const generateLiteratureReview = async () => {
    try {
      setGeneratingReview(true);
      const res = await fetch(`/api/research/projects/${projectId}/generate-literature-review`, {
        method: "POST"
      });
      
      if (res.ok) {
        const data = await res.json();
        setLiteratureReview(data.literature_review);
      }
    } catch (error) {
      console.error("Failed to generate review:", error);
      setLiteratureReview("This is a mock literature review generated based on your project documents.\n\nThe field of AI in education has seen significant growth in recent years. Smith and Doe (2023) demonstrated how AI-driven personalization in MOOCs can improve student engagement by 45%. Their findings were corroborated by Johnson (2022), who found that machine learning-based adaptive assessments resulted in more accurate predictions of student performance.\n\nHowever, as Williams and Brown (2024) note, ethical considerations must be at the forefront of EdTech AI development...");
    } finally {
      setGeneratingReview(false);
    }
  };

  if (loading || !project) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a] flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-purple-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a]">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center gap-4">
            <Link href="/research" className="p-2 hover:bg-white/10 rounded-lg transition-colors">
              <ArrowLeft className="w-5 h-5 text-gray-400" />
            </Link>
            <div className="flex-1">
              <h1 className="text-xl font-bold text-white">{project.title}</h1>
              {project.field && (
                <p className="text-sm text-purple-400">{project.field}</p>
              )}
            </div>
            <div className="px-3 py-1 rounded-full bg-purple-500/20 text-purple-400 text-sm capitalize">
              {project.status.replace("_", " ")}
            </div>
          </div>
        </div>
      </header>

      {/* Tabs */}
      <div className="border-b border-white/10 bg-black/10">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex gap-1">
            {[
              { key: "overview", icon: BookOpen, label: "Overview" },
              { key: "documents", icon: FileText, label: "Documents" },
              { key: "citations", icon: Quote, label: "Citations" },
              { key: "writing", icon: FileEdit, label: "Writing" }
            ].map(({ key, icon: Icon, label }) => (
              <button
                key={key}
                onClick={() => setActiveTab(key as typeof activeTab)}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === key
                    ? "text-purple-400 border-purple-500"
                    : "text-gray-400 border-transparent hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4" />
                {label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Overview Tab */}
        {activeTab === "overview" && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Info */}
            <div className="lg:col-span-2 space-y-6">
              {project.description && (
                <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
                  <h3 className="text-lg font-semibold text-white mb-3">Description</h3>
                  <p className="text-gray-300">{project.description}</p>
                </div>
              )}
              
              {/* Research Questions */}
              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-white">Research Questions</h3>
                  <button
                    onClick={() => setShowAddQuestion(true)}
                    className="flex items-center gap-1 text-sm text-purple-400 hover:text-purple-300"
                  >
                    <Plus className="w-4 h-4" />
                    Add
                  </button>
                </div>
                {project.research_questions && project.research_questions.length > 0 ? (
                  <ul className="space-y-3">
                    {project.research_questions.map((q, i) => (
                      <li key={i} className="flex items-start gap-3 text-gray-300">
                        <span className="flex-shrink-0 w-6 h-6 rounded-full bg-purple-500/20 text-purple-400 text-sm flex items-center justify-center">
                          {i + 1}
                        </span>
                        {q}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-gray-500">No research questions added yet.</p>
                )}
              </div>
              
              {/* Keywords */}
              {project.keywords && project.keywords.length > 0 && (
                <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
                  <h3 className="text-lg font-semibold text-white mb-3">Keywords</h3>
                  <div className="flex flex-wrap gap-2">
                    {project.keywords.map((kw, i) => (
                      <span key={i} className="px-3 py-1 bg-purple-500/20 text-purple-300 rounded-full text-sm">
                        {kw}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
            
            {/* Sidebar Stats */}
            <div className="space-y-4">
              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
                <div className="flex items-center gap-3 text-gray-300">
                  <FileText className="w-5 h-5 text-blue-400" />
                  <span>{project.documents.length} Documents</span>
                </div>
              </div>
              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
                <div className="flex items-center gap-3 text-gray-300">
                  <Quote className="w-5 h-5 text-cyan-400" />
                  <span>{project.citations.length} Citations</span>
                </div>
              </div>
              <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
                <div className="flex items-center gap-3 text-gray-300">
                  <FileEdit className="w-5 h-5 text-green-400" />
                  <span>{project.drafts.length} Drafts</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Documents Tab */}
        {activeTab === "documents" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-white">Research Documents</h2>
              <button
                onClick={() => setShowAddDoc(true)}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity"
              >
                <Plus className="w-4 h-4" />
                Add Document
              </button>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {project.documents.map((doc) => (
                <div key={doc.id} className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-5">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <FileText className="w-5 h-5 text-blue-400" />
                      <span className="text-xs text-gray-500 uppercase">{doc.type}</span>
                    </div>
                    {doc.is_processed ? (
                      <span className="flex items-center gap-1 text-xs text-green-400">
                        <Check className="w-3 h-3" />
                        Analyzed
                      </span>
                    ) : (
                      <button
                        onClick={() => analyzeDocument(doc.id)}
                        className="flex items-center gap-1 text-xs text-purple-400 hover:text-purple-300"
                      >
                        <Brain className="w-3 h-3" />
                        Analyze
                      </button>
                    )}
                  </div>
                  
                  <h4 className="font-medium text-white mb-2">{doc.title}</h4>
                  
                  {doc.authors && (
                    <p className="text-sm text-gray-400 mb-1">
                      {doc.authors.join(", ")} {doc.year && `(${doc.year})`}
                    </p>
                  )}
                  
                  {doc.ai_summary && (
                    <p className="text-sm text-gray-300 mt-3 line-clamp-3">{doc.ai_summary}</p>
                  )}
                  
                  {doc.themes && doc.themes.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-3">
                      {doc.themes.map((theme, i) => (
                        <span key={i} className="px-2 py-0.5 bg-white/5 text-gray-400 text-xs rounded">
                          {theme}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Citations Tab */}
        {activeTab === "citations" && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-white">Citations & References</h2>
              <button
                onClick={() => setShowAddCitation(true)}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity"
              >
                <Plus className="w-4 h-4" />
                Add Citation
              </button>
            </div>
            
            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl divide-y divide-white/10">
              {project.citations.map((cit) => (
                <div key={cit.id} className="p-4 flex items-start justify-between">
                  <div>
                    <span className="text-sm text-purple-400 font-mono">[{cit.key}]</span>
                    <p className="text-white mt-1">{cit.title}</p>
                    {cit.authors && (
                      <p className="text-sm text-gray-400 mt-0.5">
                        {cit.authors.join(", ")} {cit.year && `(${cit.year})`}
                      </p>
                    )}
                  </div>
                  <button className="p-1 text-gray-500 hover:text-red-400">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
              
              {project.citations.length === 0 && (
                <div className="p-8 text-center text-gray-500">
                  No citations added yet. Add your first citation.
                </div>
              )}
            </div>
          </div>
        )}

        {/* Writing Tab */}
        {activeTab === "writing" && (
          <div className="space-y-6">
            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-white flex items-center gap-2">
                  <Lightbulb className="w-5 h-5 text-yellow-400" />
                  AI Literature Review Generator
                </h3>
                <button
                  onClick={generateLiteratureReview}
                  disabled={generatingReview}
                  className="flex items-center gap-2 px-4 py-2 bg-purple-600/20 border border-purple-500/30 rounded-lg text-purple-400 hover:bg-purple-600/30 transition-colors disabled:opacity-50"
                >
                  {generatingReview ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Brain className="w-4 h-4" />
                      Generate Review
                    </>
                  )}
                </button>
              </div>
              
              <p className="text-sm text-gray-400 mb-4">
                Generate a literature review based on your analyzed documents. The AI will synthesize findings and identify themes.
              </p>
              
              {literatureReview && (
                <div className="bg-black/20 border border-white/10 rounded-lg p-4 mt-4">
                  <h4 className="text-sm font-medium text-purple-400 mb-2">Generated Literature Review</h4>
                  <div className="text-gray-300 whitespace-pre-wrap">{literatureReview}</div>
                </div>
              )}
            </div>
            
            {/* Drafts List */}
            <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-white">Drafts</h3>
                <button className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity">
                  <Plus className="w-4 h-4" />
                  New Draft
                </button>
              </div>
              
              <div className="space-y-2">
                {project.drafts.map((draft) => (
                  <div key={draft.id} className="flex items-center justify-between p-3 bg-black/20 rounded-lg">
                    <div className="flex items-center gap-3">
                      <FileEdit className="w-4 h-4 text-green-400" />
                      <span className="text-white">{draft.title}</span>
                      <span className="text-xs text-gray-500">v{draft.version}</span>
                    </div>
                    <button className="text-sm text-purple-400 hover:text-purple-300">
                      Open
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Add Document Modal */}
      {showAddDoc && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#1a1a2e] border border-white/10 rounded-xl p-6 w-full max-w-lg mx-4">
            <h2 className="text-xl font-bold text-white mb-6">Add Document</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Title *</label>
                <input
                  type="text"
                  value={docTitle}
                  onChange={(e) => setDocTitle(e.target.value)}
                  placeholder="Document title"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Authors (comma separated)</label>
                <input
                  type="text"
                  value={docAuthors}
                  onChange={(e) => setDocAuthors(e.target.value)}
                  placeholder="Smith, J., Doe, A."
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Year</label>
                <input
                  type="number"
                  value={docYear}
                  onChange={(e) => setDocYear(e.target.value)}
                  placeholder="2024"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Content / Abstract</label>
                <textarea
                  value={docContent}
                  onChange={(e) => setDocContent(e.target.value)}
                  placeholder="Paste the document content or abstract here..."
                  rows={6}
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50 resize-none"
                />
              </div>
            </div>
            
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowAddDoc(false)}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={addDocument}
                disabled={!docTitle.trim()}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                Add Document
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add Citation Modal */}
      {showAddCitation && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#1a1a2e] border border-white/10 rounded-xl p-6 w-full max-w-lg mx-4">
            <h2 className="text-xl font-bold text-white mb-6">Add Citation</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Authors * (comma separated)</label>
                <input
                  type="text"
                  value={citAuthors}
                  onChange={(e) => setCitAuthors(e.target.value)}
                  placeholder="Smith, J., Doe, A."
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Title *</label>
                <input
                  type="text"
                  value={citTitle}
                  onChange={(e) => setCitTitle(e.target.value)}
                  placeholder="Publication title"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                />
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Year</label>
                  <input
                    type="number"
                    value={citYear}
                    onChange={(e) => setCitYear(e.target.value)}
                    placeholder="2024"
                    className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                  />
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Journal</label>
                  <input
                    type="text"
                    value={citJournal}
                    onChange={(e) => setCitJournal(e.target.value)}
                    placeholder="Journal name"
                    className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
                  />
                </div>
              </div>
            </div>
            
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowAddCitation(false)}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={addCitation}
                disabled={!citTitle.trim() || !citAuthors.trim()}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                Add Citation
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Add Research Question Modal */}
      {showAddQuestion && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#1a1a2e] border border-white/10 rounded-xl p-6 w-full max-w-lg mx-4">
            <h2 className="text-xl font-bold text-white mb-6">Add Research Question</h2>
            
            <div>
              <label className="block text-sm text-gray-400 mb-1">Question *</label>
              <textarea
                value={newQuestion}
                onChange={(e) => setNewQuestion(e.target.value)}
                placeholder="What is your research question?"
                rows={3}
                className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500/50 resize-none"
              />
            </div>
            
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowAddQuestion(false)}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={addResearchQuestion}
                disabled={!newQuestion.trim()}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                Add Question
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

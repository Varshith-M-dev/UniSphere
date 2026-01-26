"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { 
  Users, 
  Plus, 
  MessageSquare, 
  FileText, 
  Video,
  Lock,
  Globe,
  Clock,
  ChevronRight,
  Search,
  Filter,
  Sparkles
} from "lucide-react";

interface Room {
  id: number;
  name: string;
  description?: string;
  room_type: string;
  status: string;
  is_private: boolean;
  owner_id: number;
  message_count: number;
  document_count: number;
  allow_ai_assistant: boolean;
  last_activity: string;
  created_at: string;
}

const roomTypeConfig: Record<string, { icon: React.ReactNode; color: string; label: string }> = {
  classroom: { icon: <Video className="w-4 h-4" />, color: "text-blue-400", label: "Classroom" },
  research: { icon: <FileText className="w-4 h-4" />, color: "text-purple-400", label: "Research" },
  study_group: { icon: <Users className="w-4 h-4" />, color: "text-green-400", label: "Study Group" },
  office_hours: { icon: <Clock className="w-4 h-4" />, color: "text-yellow-400", label: "Office Hours" },
  project: { icon: <MessageSquare className="w-4 h-4" />, color: "text-cyan-400", label: "Project" },
};

export default function CollaboratePage() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [loading, setLoading] = useState(true);
  const [showNewRoom, setShowNewRoom] = useState(false);
  const [filterType, setFilterType] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");
  
  // New room form
  const [newName, setNewName] = useState("");
  const [newDescription, setNewDescription] = useState("");
  const [newType, setNewType] = useState("study_group");
  const [newPrivate, setNewPrivate] = useState(false);

  useEffect(() => {
    fetchRooms();
  }, [filterType]);

  const fetchRooms = async () => {
    try {
      setLoading(true);
      const typeParam = filterType !== "all" ? `?room_type=${filterType}` : "";
      const res = await fetch(`/api/collaboration/rooms${typeParam}`);
      if (res.ok) {
        const data = await res.json();
        setRooms(data);
      }
    } catch (error) {
      console.error("Failed to fetch rooms:", error);
      // Mock data for demo
      setRooms([
        {
          id: 1,
          name: "AI Study Group",
          description: "Weekly discussions on AI and machine learning concepts",
          room_type: "study_group",
          status: "active",
          is_private: false,
          owner_id: 1,
          message_count: 156,
          document_count: 8,
          allow_ai_assistant: true,
          last_activity: "2024-01-26T10:30:00Z",
          created_at: "2024-01-01T09:00:00Z"
        },
        {
          id: 2,
          name: "CS301 Virtual Classroom",
          description: "Official classroom for Computer Science 301",
          room_type: "classroom",
          status: "active",
          is_private: false,
          owner_id: 2,
          message_count: 89,
          document_count: 12,
          allow_ai_assistant: true,
          last_activity: "2024-01-26T09:15:00Z",
          created_at: "2024-01-05T08:00:00Z"
        },
        {
          id: 3,
          name: "Research Collaboration - NLP",
          description: "Collaborative space for NLP research team",
          room_type: "research",
          status: "active",
          is_private: true,
          owner_id: 1,
          message_count: 234,
          document_count: 15,
          allow_ai_assistant: true,
          last_activity: "2024-01-26T11:00:00Z",
          created_at: "2024-01-10T10:00:00Z"
        },
        {
          id: 4,
          name: "Prof. Smith Office Hours",
          description: "Drop in for questions about coursework",
          room_type: "office_hours",
          status: "scheduled",
          is_private: false,
          owner_id: 3,
          message_count: 45,
          document_count: 2,
          allow_ai_assistant: false,
          last_activity: "2024-01-25T15:00:00Z",
          created_at: "2024-01-15T12:00:00Z"
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const createRoom = async () => {
    if (!newName.trim()) return;
    
    try {
      const res = await fetch("/api/collaboration/rooms", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: newName,
          description: newDescription,
          room_type: newType,
          is_private: newPrivate
        })
      });
      
      if (res.ok) {
        setShowNewRoom(false);
        setNewName("");
        setNewDescription("");
        setNewType("study_group");
        setNewPrivate(false);
        fetchRooms();
      }
    } catch (error) {
      console.error("Failed to create room:", error);
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const hours = Math.floor(diff / (1000 * 60 * 60));
    
    if (hours < 1) return "Just now";
    if (hours < 24) return `${hours}h ago`;
    if (hours < 48) return "Yesterday";
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  const filteredRooms = rooms.filter(room => 
    room.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    (room.description && room.description.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a]">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-cyan-500 flex items-center justify-center">
                <Users className="w-5 h-5 text-white" />
              </div>
              <span className="text-xl font-bold text-white">Collaboration Hub</span>
            </Link>
          </div>
          
          <button
            onClick={() => setShowNewRoom(true)}
            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-green-600 to-cyan-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity"
          >
            <Plus className="w-4 h-4" />
            Create Room
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                <Users className="w-5 h-5 text-green-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">{rooms.length}</p>
                <p className="text-sm text-gray-400">Active Rooms</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                <MessageSquare className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {rooms.reduce((sum, r) => sum + r.message_count, 0)}
                </p>
                <p className="text-sm text-gray-400">Messages</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
                <FileText className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {rooms.reduce((sum, r) => sum + r.document_count, 0)}
                </p>
                <p className="text-sm text-gray-400">Shared Files</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-cyan-500/20 flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-cyan-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-white">
                  {rooms.filter(r => r.allow_ai_assistant).length}
                </p>
                <p className="text-sm text-gray-400">AI-Enabled</p>
              </div>
            </div>
          </div>
        </div>

        {/* Search & Filters */}
        <div className="flex flex-col md:flex-row items-start md:items-center gap-4 mb-6">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search rooms..."
              className="w-full pl-10 pr-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-green-500/50"
            />
          </div>
          
          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-gray-400" />
            {["all", "study_group", "classroom", "research", "office_hours"].map((type) => (
              <button
                key={type}
                onClick={() => setFilterType(type)}
                className={`px-3 py-1 rounded-full text-sm transition-all ${
                  filterType === type
                    ? "bg-green-500/30 text-green-300 border border-green-500/50"
                    : "bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10"
                }`}
              >
                {type === "all" ? "All" : roomTypeConfig[type]?.label || type}
              </button>
            ))}
          </div>
        </div>

        {/* Rooms Grid */}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="w-8 h-8 border-2 border-green-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredRooms.map((room) => {
              const typeConfig = roomTypeConfig[room.room_type] || roomTypeConfig.study_group;
              
              return (
                <Link
                  key={room.id}
                  href={`/collaborate/${room.id}`}
                  className="group bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6 hover:bg-white/10 hover:border-green-500/30 transition-all"
                >
                  {/* Header */}
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-2">
                      <div className={`p-2 rounded-lg bg-white/5 ${typeConfig.color}`}>
                        {typeConfig.icon}
                      </div>
                      <span className={`text-xs font-medium ${typeConfig.color}`}>
                        {typeConfig.label}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      {room.is_private ? (
                        <Lock className="w-4 h-4 text-yellow-500" />
                      ) : (
                        <Globe className="w-4 h-4 text-green-500" />
                      )}
                      {room.allow_ai_assistant && (
                        <Sparkles className="w-4 h-4 text-cyan-400" />
                      )}
                    </div>
                  </div>
                  
                  {/* Title & Description */}
                  <h3 className="text-lg font-semibold text-white mb-2 flex items-center gap-2">
                    {room.name}
                    <ChevronRight className="w-4 h-4 text-gray-500 group-hover:text-green-400 transition-colors" />
                  </h3>
                  {room.description && (
                    <p className="text-sm text-gray-400 mb-4 line-clamp-2">
                      {room.description}
                    </p>
                  )}
                  
                  {/* Stats */}
                  <div className="flex items-center gap-4 text-sm text-gray-500 mb-4">
                    <div className="flex items-center gap-1">
                      <MessageSquare className="w-3.5 h-3.5" />
                      <span>{room.message_count}</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <FileText className="w-3.5 h-3.5" />
                      <span>{room.document_count}</span>
                    </div>
                  </div>
                  
                  {/* Last Activity */}
                  <div className="pt-4 border-t border-white/5 flex items-center justify-between text-xs text-gray-500">
                    <span>Active {formatDate(room.last_activity)}</span>
                    <span className={`px-2 py-0.5 rounded-full ${
                      room.status === "active" 
                        ? "bg-green-500/20 text-green-400" 
                        : "bg-yellow-500/20 text-yellow-400"
                    }`}>
                      {room.status}
                    </span>
                  </div>
                </Link>
              );
            })}
            
            {/* Create Room Card */}
            <button
              onClick={() => setShowNewRoom(true)}
              className="flex flex-col items-center justify-center gap-3 bg-white/5 backdrop-blur-sm border border-dashed border-white/20 rounded-xl p-6 hover:bg-white/10 hover:border-green-500/30 transition-all min-h-[250px]"
            >
              <div className="w-12 h-12 rounded-full bg-green-500/20 flex items-center justify-center">
                <Plus className="w-6 h-6 text-green-400" />
              </div>
              <span className="text-gray-400">Create New Room</span>
            </button>
          </div>
        )}
      </main>

      {/* New Room Modal */}
      {showNewRoom && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[#1a1a2e] border border-white/10 rounded-xl p-6 w-full max-w-lg mx-4">
            <h2 className="text-xl font-bold text-white mb-6">Create Collaboration Room</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Room Name *</label>
                <input
                  type="text"
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  placeholder="e.g., AI Study Group"
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-green-500/50"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-1">Description</label>
                <textarea
                  value={newDescription}
                  onChange={(e) => setNewDescription(e.target.value)}
                  placeholder="What's this room about?"
                  rows={3}
                  className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-green-500/50 resize-none"
                />
              </div>
              
              <div>
                <label className="block text-sm text-gray-400 mb-2">Room Type</label>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(roomTypeConfig).map(([type, config]) => (
                    <button
                      key={type}
                      onClick={() => setNewType(type)}
                      className={`flex items-center gap-2 px-3 py-2 rounded-lg border transition-all ${
                        newType === type
                          ? "bg-green-500/20 border-green-500/50 text-white"
                          : "bg-white/5 border-white/10 text-gray-400 hover:bg-white/10"
                      }`}
                    >
                      <span className={config.color}>{config.icon}</span>
                      <span className="text-sm">{config.label}</span>
                    </button>
                  ))}
                </div>
              </div>
              
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setNewPrivate(!newPrivate)}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    newPrivate ? "bg-green-500" : "bg-gray-600"
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white transition-transform ${
                    newPrivate ? "translate-x-6" : "translate-x-0.5"
                  }`} />
                </button>
                <span className="text-gray-400 text-sm">Private room (invite only)</span>
              </div>
            </div>
            
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowNewRoom(false)}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={createRoom}
                disabled={!newName.trim()}
                className="px-4 py-2 bg-gradient-to-r from-green-600 to-cyan-600 rounded-lg text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Create Room
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

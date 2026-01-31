"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { 
  ArrowLeft,
  Send,
  Paperclip,
  Sparkles,
  Users,
  FileText,
  MessageSquare,
  Settings,
  Plus,
  Pin,
  MoreVertical,
  ThumbsUp,
  Heart,
  Smile,
  Bot,
  User
} from "lucide-react";

interface Message {
  id: number;
  content: string;
  message_type: string;
  user_id: number | null;
  is_pinned: boolean;
  reactions: Record<string, number[]>;
  created_at: string;
}

interface Document {
  id: number;
  title: string;
  description?: string;
  file_name?: string;
  ai_summary?: string;
  view_count: number;
  uploaded_at: string;
}

interface Thread {
  id: number;
  title: string;
  description?: string;
  is_pinned: boolean;
  is_resolved: boolean;
  reply_count: number;
  created_at: string;
}

interface Room {
  id: number;
  name: string;
  description?: string;
  room_type: string;
  allow_ai_assistant: boolean;
  ai_persona?: string;
  owner_id: number;
  message_count: number;
  document_count: number;
}

export default function RoomDetailPage() {
  const params = useParams();
  const roomId = params.roomId;
  
  const [room, setRoom] = useState<Room | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [threads, setThreads] = useState<Thread[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"chat" | "documents" | "threads">("chat");
  
  const [newMessage, setNewMessage] = useState("");
  const [sendingMessage, setSendingMessage] = useState(false);
  const [useAI, setUseAI] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchRoom();
    fetchMessages();
    fetchDocuments();
    fetchThreads();
  }, [roomId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const fetchRoom = async () => {
    try {
      const res = await fetch(`/api/collaboration/rooms/${roomId}`);
      if (res.ok) {
        const data = await res.json();
        setRoom(data);
      }
    } catch (error) {
      console.error("Failed to fetch room:", error);
      setRoom({
        id: Number(roomId),
        name: "AI Study Group",
        description: "Weekly discussions on AI and machine learning concepts",
        room_type: "study_group",
        allow_ai_assistant: true,
        ai_persona: "tutor",
        owner_id: 1,
        message_count: 156,
        document_count: 8
      });
    } finally {
      setLoading(false);
    }
  };

  const fetchMessages = async () => {
    try {
      const res = await fetch(`/api/collaboration/rooms/${roomId}/messages`);
      if (res.ok) {
        const data = await res.json();
        setMessages(data.reverse());
      }
    } catch (error) {
      console.error("Failed to fetch messages:", error);
      // Mock data
      setMessages([
        {
          id: 1,
          content: "Hey everyone! Welcome to the AI Study Group. Let's start discussing neural networks today.",
          message_type: "text",
          user_id: 1,
          is_pinned: true,
          reactions: { "👍": [2, 3], "🔥": [4] },
          created_at: "2024-01-26T09:00:00Z"
        },
        {
          id: 2,
          content: "Great! I've been reading about transformers. Can someone explain attention mechanisms?",
          message_type: "text",
          user_id: 2,
          is_pinned: false,
          reactions: {},
          created_at: "2024-01-26T09:05:00Z"
        },
        {
          id: 3,
          content: "Attention mechanisms allow the model to focus on different parts of the input when producing output. Think of it like highlighting important words in a sentence when translating.\n\nThe key insight is that not all input tokens are equally important for generating each output token. The attention mechanism learns to assign different weights to different input tokens.\n\nHere's a simplified explanation:\n1. Query (Q): What we're looking for\n2. Key (K): What we're comparing against\n3. Value (V): The actual information\n\nThe attention score = softmax(Q·K^T / √d_k) × V",
          message_type: "ai_response",
          user_id: null,
          is_pinned: false,
          reactions: { "❤️": [1, 2] },
          created_at: "2024-01-26T09:06:00Z"
        },
        {
          id: 4,
          content: "That's a great explanation! Thanks AI tutor 🙏",
          message_type: "text",
          user_id: 2,
          is_pinned: false,
          reactions: {},
          created_at: "2024-01-26T09:10:00Z"
        }
      ]);
    }
  };

  const fetchDocuments = async () => {
    try {
      const res = await fetch(`/api/collaboration/rooms/${roomId}/documents`);
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (error) {
      console.error("Failed to fetch documents:", error);
      setDocuments([
        { id: 1, title: "Attention Is All You Need (Paper)", file_name: "attention.pdf", view_count: 24, uploaded_at: "2024-01-20T10:00:00Z" },
        { id: 2, title: "Neural Network Fundamentals", file_name: "nn_basics.pdf", view_count: 18, uploaded_at: "2024-01-15T09:00:00Z" }
      ]);
    }
  };

  const fetchThreads = async () => {
    try {
      const res = await fetch(`/api/collaboration/rooms/${roomId}/threads`);
      if (res.ok) {
        const data = await res.json();
        setThreads(data);
      }
    } catch (error) {
      console.error("Failed to fetch threads:", error);
      setThreads([
        { id: 1, title: "Resources for learning PyTorch", is_pinned: true, is_resolved: false, reply_count: 12, created_at: "2024-01-22T11:00:00Z" },
        { id: 2, title: "Question about backpropagation", is_pinned: false, is_resolved: true, reply_count: 8, created_at: "2024-01-21T14:00:00Z" }
      ]);
    }
  };

  const sendMessage = async () => {
    if (!newMessage.trim() || sendingMessage) return;
    
    setSendingMessage(true);
    
    try {
      if (useAI && room?.allow_ai_assistant) {
        // Send to AI
        const res = await fetch(`/api/collaboration/rooms/${roomId}/ai-chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: newMessage })
        });
        
        if (res.ok) {
          const data = await res.json();
          setMessages(prev => [...prev, 
            {
              id: Date.now(),
              content: newMessage,
              message_type: "text",
              user_id: 1,
              is_pinned: false,
              reactions: {},
              created_at: new Date().toISOString()
            },
            {
              id: Date.now() + 1,
              content: data.ai_response?.content || "AI response",
              message_type: "ai_response",
              user_id: null,
              is_pinned: false,
              reactions: {},
              created_at: new Date().toISOString()
            }
          ]);
        }
      } else {
        // Send regular message
        const res = await fetch(`/api/collaboration/rooms/${roomId}/messages`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content: newMessage })
        });
        
        if (res.ok) {
          const data = await res.json();
          setMessages(prev => [...prev, {
            id: data.id || Date.now(),
            content: newMessage,
            message_type: "text",
            user_id: 1,
            is_pinned: false,
            reactions: {},
            created_at: new Date().toISOString()
          }]);
        } else {
          // Add locally for demo
          setMessages(prev => [...prev, {
            id: Date.now(),
            content: newMessage,
            message_type: "text",
            user_id: 1,
            is_pinned: false,
            reactions: {},
            created_at: new Date().toISOString()
          }]);
        }
      }
      
      setNewMessage("");
    } catch (error) {
      console.error("Failed to send message:", error);
      // Add message locally for demo
      setMessages(prev => [...prev, {
        id: Date.now(),
        content: newMessage,
        message_type: "text",
        user_id: 1,
        is_pinned: false,
        reactions: {},
        created_at: new Date().toISOString()
      }]);
      setNewMessage("");
    } finally {
      setSendingMessage(false);
    }
  };

  const formatTime = (dateStr: string) => {
    return new Date(dateStr).toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit"
    });
  };

  if (loading || !room) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a] flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-green-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a1a] via-[#0f0f2a] to-[#1a0a2a] flex flex-col">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center gap-4">
            <Link href="/collaborate" className="p-2 hover:bg-white/10 rounded-lg transition-colors">
              <ArrowLeft className="w-5 h-5 text-gray-400" />
            </Link>
            <div className="flex-1">
              <h1 className="text-xl font-bold text-white flex items-center gap-2">
                {room.name}
                {room.allow_ai_assistant && <Sparkles className="w-4 h-4 text-cyan-400" />}
              </h1>
              {room.description && (
                <p className="text-sm text-gray-400">{room.description}</p>
              )}
            </div>
            <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
              <Settings className="w-5 h-5 text-gray-400" />
            </button>
          </div>
        </div>
      </header>

      {/* Tabs */}
      <div className="border-b border-white/10 bg-black/10">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex gap-1">
            {[
              { key: "chat", icon: MessageSquare, label: "Chat" },
              { key: "documents", icon: FileText, label: "Documents" },
              { key: "threads", icon: Users, label: "Threads" }
            ].map(({ key, icon: Icon, label }) => (
              <button
                key={key}
                onClick={() => setActiveTab(key as typeof activeTab)}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === key
                    ? "text-green-400 border-green-500"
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

      {/* Main Content */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-4 flex flex-col overflow-hidden">
        {activeTab === "chat" && (
          <div className="flex flex-col flex-1 overflow-hidden">
            {/* Messages */}
            <div className="flex-1 overflow-y-auto space-y-4 pb-4">
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex gap-3 ${msg.is_pinned ? "bg-yellow-500/5 -mx-4 px-4 py-2 rounded-lg border border-yellow-500/20" : ""}`}
                >
                  {/* Avatar */}
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    msg.message_type === "ai_response"
                      ? "bg-gradient-to-br from-cyan-500 to-blue-500"
                      : "bg-gradient-to-br from-purple-500 to-pink-500"
                  }`}>
                    {msg.message_type === "ai_response" ? (
                      <Bot className="w-4 h-4 text-white" />
                    ) : (
                      <User className="w-4 h-4 text-white" />
                    )}
                  </div>
                  
                  {/* Message Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`font-medium ${
                        msg.message_type === "ai_response" ? "text-cyan-400" : "text-white"
                      }`}>
                        {msg.message_type === "ai_response" ? "AI Tutor" : `User ${msg.user_id}`}
                      </span>
                      <span className="text-xs text-gray-500">{formatTime(msg.created_at)}</span>
                      {msg.is_pinned && <Pin className="w-3 h-3 text-yellow-500" />}
                    </div>
                    
                    <div className={`text-gray-300 whitespace-pre-wrap ${
                      msg.message_type === "ai_response" ? "bg-cyan-500/10 border border-cyan-500/20 rounded-lg p-3" : ""
                    }`}>
                      {msg.content}
                    </div>
                    
                    {/* Reactions */}
                    {Object.keys(msg.reactions || {}).length > 0 && (
                      <div className="flex gap-1 mt-2">
                        {Object.entries(msg.reactions).map(([emoji, users]) => (
                          <button
                            key={emoji}
                            className="flex items-center gap-1 px-2 py-0.5 bg-white/5 rounded-full text-sm hover:bg-white/10"
                          >
                            <span>{emoji}</span>
                            <span className="text-gray-400">{(users as number[]).length}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                  
                  {/* Actions */}
                  <button className="p-1 text-gray-500 hover:text-white opacity-0 group-hover:opacity-100">
                    <MoreVertical className="w-4 h-4" />
                  </button>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>
            
            {/* Message Input */}
            <div className="border-t border-white/10 pt-4">
              <div className="flex items-center gap-2 mb-2">
                {room.allow_ai_assistant && (
                  <button
                    onClick={() => setUseAI(!useAI)}
                    className={`flex items-center gap-1 px-3 py-1 rounded-full text-sm transition-all ${
                      useAI
                        ? "bg-cyan-500/30 text-cyan-300 border border-cyan-500/50"
                        : "bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10"
                    }`}
                  >
                    <Sparkles className="w-3 h-3" />
                    Ask AI
                  </button>
                )}
              </div>
              
              <div className="flex items-end gap-2">
                <button className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors">
                  <Paperclip className="w-5 h-5" />
                </button>
                
                <div className="flex-1 relative">
                  <textarea
                    value={newMessage}
                    onChange={(e) => setNewMessage(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault();
                        sendMessage();
                      }
                    }}
                    placeholder={useAI ? "Ask the AI tutor..." : "Type a message..."}
                    rows={1}
                    className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-green-500/50 resize-none"
                  />
                </div>
                
                <button
                  onClick={sendMessage}
                  disabled={!newMessage.trim() || sendingMessage}
                  className="p-3 bg-gradient-to-r from-green-600 to-cyan-600 rounded-xl text-white hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === "documents" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-white">Shared Documents</h3>
              <button className="flex items-center gap-2 px-3 py-1.5 bg-green-500/20 border border-green-500/30 rounded-lg text-green-400 text-sm hover:bg-green-500/30 transition-colors">
                <Plus className="w-4 h-4" />
                Share Document
              </button>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {documents.map((doc) => (
                <div key={doc.id} className="bg-white/5 border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                      <FileText className="w-5 h-5 text-blue-400" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h4 className="font-medium text-white truncate">{doc.title}</h4>
                      {doc.file_name && (
                        <p className="text-sm text-gray-500">{doc.file_name}</p>
                      )}
                      <p className="text-xs text-gray-500 mt-1">{doc.view_count} views</p>
                    </div>
                  </div>
                  {doc.ai_summary && (
                    <p className="text-sm text-gray-400 mt-3 line-clamp-2">{doc.ai_summary}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "threads" && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-white">Discussion Threads</h3>
              <button className="flex items-center gap-2 px-3 py-1.5 bg-green-500/20 border border-green-500/30 rounded-lg text-green-400 text-sm hover:bg-green-500/30 transition-colors">
                <Plus className="w-4 h-4" />
                New Thread
              </button>
            </div>
            
            <div className="space-y-2">
              {threads.map((thread) => (
                <div key={thread.id} className="bg-white/5 border border-white/10 rounded-xl p-4 hover:bg-white/10 transition-colors cursor-pointer">
                  <div className="flex items-start gap-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        {thread.is_pinned && <Pin className="w-3 h-3 text-yellow-500" />}
                        <h4 className="font-medium text-white">{thread.title}</h4>
                        {thread.is_resolved && (
                          <span className="px-2 py-0.5 bg-green-500/20 text-green-400 text-xs rounded-full">
                            Resolved
                          </span>
                        )}
                      </div>
                      <p className="text-sm text-gray-500">{thread.reply_count} replies</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

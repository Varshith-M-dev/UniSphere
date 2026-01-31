"use client";

import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useRouter } from 'next/navigation';

/**
 * Authentication Context for UniSphere AI
 * Manages user authentication state and provides auth methods
 */

export interface User {
    id: number;
    email: string;
    first_name?: string;
    last_name?: string;
    role: 'student' | 'lecturer' | 'researcher' | 'admin';
    avatar_url?: string;
    bio?: string;
    is_verified: boolean;
}

interface AuthContextType {
    user: User | null;
    loading: boolean;
    error: string | null;
    login: (email: string, password: string) => Promise<void>;
    signup: (data: SignupData) => Promise<void>;
    logout: () => Promise<void>;
    refreshUser: () => Promise<void>;
}

interface SignupData {
    email: string;
    password: string;
    first_name?: string;
    last_name?: string;
    role?: 'student' | 'lecturer' | 'researcher' | 'admin';
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const router = useRouter();

    // Check authentication on mount
    useEffect(() => {
        checkAuth();
    }, []);

    async function checkAuth() {
        const token = localStorage.getItem('access_token');

        if (!token) {
            setLoading(false);
            return;
        }

        try {
            const response = await fetch('http://localhost:8000/auth/me', {
                headers: {
                    'Authorization': `Bearer ${token}`,
                },
            });

            if (response.ok) {
                const userData = await response.json();
                setUser(userData);
            } else {
                // Token invalid, clear it
                localStorage.removeItem('access_token');
                setUser(null);
            }
        } catch (err) {
            console.error('Auth check failed:', err);
            localStorage.removeItem('access_token');
            setUser(null);
        } finally {
            setLoading(false);
        }
    }

    async function login(email: string, password: string) {
        setError(null);
        setLoading(true);

        try {
            // FastAPI Users expects form data for login
            const formData = new URLSearchParams();
            formData.append('username', email);
            formData.append('password', password);

            const response = await fetch('http://localhost:8000/auth/jwt/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Login failed');
            }

            const data = await response.json();
            localStorage.setItem('access_token', data.access_token);

            // Fetch user data
            await checkAuth();

            // Redirect to dashboard based on role
            if (user?.role) {
                router.push(`/dashboard/${user.role}`);
            } else {
                router.push('/dashboard');
            }
        } catch (err: any) {
            setError(err.message);
            throw err;
        } finally {
            setLoading(false);
        }
    }

    async function signup(data: SignupData) {
        setError(null);
        setLoading(true);

        // #region agent log
        fetch('http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'AuthContext.tsx:signup',message:'signup called',data:{email:data.email,role:data.role},timestamp:Date.now(),sessionId:'debug-session',hypothesisId:'H-D'})}).catch(()=>{});
        // #endregion

        try {
            const requestBody = {
                email: data.email,
                password: data.password,
                first_name: data.first_name,
                last_name: data.last_name,
                role: data.role || 'student',
            };
            
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'AuthContext.tsx:signup',message:'sending request to backend',data:{url:'http://localhost:8000/auth/register',body:requestBody},timestamp:Date.now(),sessionId:'debug-session',hypothesisId:'H-C'})}).catch(()=>{});
            // #endregion
            
            const response = await fetch('http://localhost:8000/auth/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody),
            });

            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'AuthContext.tsx:signup',message:'response received',data:{status:response.status,ok:response.ok},timestamp:Date.now(),sessionId:'debug-session',hypothesisId:'H-B'})}).catch(()=>{});
            // #endregion

            if (!response.ok) {
                const errorData = await response.json();
                // #region agent log
                fetch('http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'AuthContext.tsx:signup',message:'error response',data:{errorData},timestamp:Date.now(),sessionId:'debug-session',hypothesisId:'H-A'})}).catch(()=>{});
                // #endregion
                throw new Error(errorData.detail || 'Registration failed');
            }

            // Auto-login after signup
            await login(data.email, data.password);
        } catch (err: any) {
            // #region agent log
            fetch('http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'AuthContext.tsx:signup',message:'catch block error',data:{errorMessage:err.message,errorName:err.name,errorStack:err.stack?.substring(0,200)},timestamp:Date.now(),sessionId:'debug-session',hypothesisId:'H-D'})}).catch(()=>{});
            // #endregion
            setError(err.message);
            throw err;
        } finally {
            setLoading(false);
        }
    }

    async function logout() {
        try {
            const token = localStorage.getItem('access_token');

            if (token) {
                await fetch('http://localhost:8000/auth/jwt/logout', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                    },
                });
            }
        } catch (err) {
            console.error('Logout request failed:', err);
        } finally {
            localStorage.removeItem('access_token');
            setUser(null);
            router.push('/');
        }
    }

    async function refreshUser() {
        await checkAuth();
    }

    return (
        <AuthContext.Provider value={{ user, loading, error, login, signup, logout, refreshUser }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}

# UniSphere AI - Testing Guide

## Overview

This document provides a comprehensive testing guide for all modules of the UniSphere AI platform.

**Application URLs:**
- Frontend: http://localhost:3001
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

---

## Starting the Application

### Backend
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm run dev
```

---

## Module Testing Checklist

### 1. Landing Page (`/`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Page loads | Modern dark theme with gradient background | ☐ |
| Logo visible | UniSphere AI logo in top-left | ☐ |
| Navigation links | Learning, AI Coach, Solutions, Research, Collaborate, Analytics | ☐ |
| Hero section | Two-column layout with headline and 3D illustration | ☐ |
| CTA buttons | "Get Started Now" and "See It in Action" buttons | ☐ |
| Responsive | Desktop navigation always visible | ☐ |

---

### 2. Signup Page (`/signup`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Navigate via "Get Started" | Signup page loads | ☐ |
| Form display | Registration form with fields | ☐ |
| Validation | Required fields highlighted | ☐ |

---

### 3. Learning Module (`/learning`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Course catalog loads | List of available courses | ☐ |
| Course cards | Title, description, chapter count | ☐ |
| Click course | Navigate to course detail page | ☐ |
| Table of Contents | Hierarchical chapter/section list | ☐ |
| Section content | Text/video content displays | ☐ |
| AI explanation buttons | Simple, Technical, Examples options | ☐ |
| Progress tracking | Visual progress indicators | ☐ |

**Course Detail Page (`/learning/[courseId]`):**

| Test | Expected Result | Status |
|------|-----------------|--------|
| TOC navigation | Expandable chapters | ☐ |
| Section links | Navigate to section content | ☐ |

**Section Page (`/learning/[courseId]/[sectionId]`):**

| Test | Expected Result | Status |
|------|-----------------|--------|
| Content loads | Section text/media displays | ☐ |
| AI Tutor panel | Ask questions feature | ☐ |
| Mark complete | Progress updates | ☐ |

---

### 4. Quiz Module (`/quiz/[quizId]`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Quiz loads | Questions displayed | ☐ |
| Answer selection | Options selectable | ☐ |
| Submit answer | Feedback shown | ☐ |
| Adaptive difficulty | Questions adjust to performance | ☐ |
| Final score | Results summary | ☐ |

---

### 5. AI Coach Module (`/coach`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Dashboard loads | Goals list and AI chat panel | ☐ |
| Goals display | Active goals with progress | ☐ |
| Create goal | Modal form works | ☐ |
| Goal milestones | Milestone list with status | ☐ |
| AI Chat | Send message to AI coach | ☐ |
| AI Response | Contextual coaching response | ☐ |
| Mentor info | Mentor profile card (if assigned) | ☐ |

**Goal Management:**

| Test | Expected Result | Status |
|------|-----------------|--------|
| Add milestone | Milestone added to goal | ☐ |
| Mark milestone complete | Status updates | ☐ |
| Goal progress | Percentage updates | ☐ |

---

### 6. Research Module (`/research`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Projects list | Research projects displayed | ☐ |
| Project stats | Document/citation counts | ☐ |
| Create project | Modal form works | ☐ |
| Filter by status | Status filter works | ☐ |

**Project Detail Page (`/research/[projectId]`):**

| Test | Expected Result | Status |
|------|-----------------|--------|
| Overview tab | Description, research questions, keywords | ☐ |
| Add research question | Question added to list | ☐ |
| Documents tab | Document list with analysis status | ☐ |
| Add document | Document modal works | ☐ |
| Analyze document | AI summary generated | ☐ |
| Citations tab | Citation list with formatting | ☐ |
| Add citation | Citation with auto-key | ☐ |
| Writing tab | Draft management | ☐ |
| Generate literature review | AI-generated review | ☐ |

---

### 7. Collaboration Module (`/collaborate`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Rooms list | Collaboration rooms displayed | ☐ |
| Room types | Icons for classroom, research, study group, etc. | ☐ |
| Room stats | Message/document counts | ☐ |
| Create room | Modal with type selection | ☐ |
| Search/filter | Find rooms by name/type | ☐ |

**Room Detail Page (`/collaborate/[roomId]`):**

| Test | Expected Result | Status |
|------|-----------------|--------|
| Chat tab | Message history | ☐ |
| Send message | Message appears in chat | ☐ |
| Ask AI toggle | Toggle activates AI mode | ☐ |
| AI response | AI responds in chat (cyan styling) | ☐ |
| Message reactions | Emoji reactions visible | ☐ |
| Documents tab | Shared documents list | ☐ |
| Share document | Document upload modal | ☐ |
| Threads tab | Discussion threads list | ☐ |
| Create thread | New thread modal | ☐ |

---

### 8. Analytics Dashboard (`/analytics`)

| Test | Expected Result | Status |
|------|-----------------|--------|
| Dashboard loads | Stats and charts display | ☐ |
| Learning streak | Current/longest streak | ☐ |
| Study time | Total and daily average | ☐ |
| Sections completed | Count displayed | ☐ |
| Quiz average | Score percentage | ☐ |
| Engagement trend | Bar chart visualization | ☐ |
| Today's progress | Real-time metrics | ☐ |
| AI usage | Total interactions count | ☐ |
| Period selector | 7D/30D/90D buttons work | ☐ |
| Export buttons | PDF/CSV buttons visible | ☐ |
| Quick stats cards | Links to other modules | ☐ |

---

### 9. Backend API Testing

**Health Endpoints:**

| Endpoint | Method | Expected Response |
|----------|--------|-------------------|
| `/` | GET | App info JSON |
| `/health` | GET | Health status |

**Authentication Endpoints (`/auth`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | User registration |
| `/auth/jwt/login` | POST | User login |
| `/auth/me` | GET | Current user profile |

**Course Endpoints (`/courses`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/courses` | GET | List courses |
| `/courses/{id}` | GET | Course details with TOC |
| `/courses/{id}/sections/{section_id}` | GET | Section content |

**AI Tutor Endpoints (`/tutor`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tutor/ask` | POST | Ask AI a question |
| `/tutor/explain/{section_id}` | POST | Get explanation |
| `/tutor/study-guide/{course_id}` | GET | Generate study guide |

**Coaching Endpoints (`/coaching`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/coaching/goals` | GET/POST | List/create goals |
| `/coaching/goals/{id}` | GET/PUT | Goal details/update |
| `/coaching/ai-chat` | POST | AI coaching chat |

**Research Endpoints (`/research`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/research/projects` | GET/POST | List/create projects |
| `/research/projects/{id}` | GET/PUT | Project details |
| `/research/projects/{id}/documents` | GET/POST | Documents |
| `/research/projects/{id}/citations` | GET/POST | Citations |
| `/research/projects/{id}/generate-literature-review` | POST | AI review |

**Collaboration Endpoints (`/collaboration`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/collaboration/rooms` | GET/POST | List/create rooms |
| `/collaboration/rooms/{id}` | GET/PUT | Room details |
| `/collaboration/rooms/{id}/messages` | GET/POST | Messages |
| `/collaboration/rooms/{id}/ai-chat` | POST | Group AI chat |
| `/collaboration/rooms/{id}/documents` | GET/POST | Shared docs |
| `/collaboration/rooms/{id}/threads` | GET/POST | Threads |

**Analytics Endpoints (`/analytics`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analytics/me/summary` | GET | User analytics summary |
| `/analytics/me/today` | GET | Today's metrics |
| `/analytics/me/streak` | GET | Learning streak |
| `/analytics/reports` | GET/POST | Reports |
| `/analytics/dashboards` | GET/POST | Custom dashboards |

---

## Common Issues & Solutions

### Frontend Issues

| Issue | Solution |
|-------|----------|
| Port 3000 in use | Frontend auto-switches to port 3001 |
| Blank page | Check browser console for errors |
| API fetch fails | Ensure backend is running on port 8000 |
| Styles missing | Clear browser cache, restart dev server |

### Backend Issues

| Issue | Solution |
|-------|----------|
| Import errors | Check all `__init__.py` files |
| Database errors | SQLite file will auto-create |
| AI responses fail | Mock mode works without API keys |
| CORS errors | Backend includes CORS middleware |

---

## Test Data

The application includes mock data for demo purposes when the backend API returns errors. This ensures the UI can be tested even without a fully configured backend.

To populate with real test data, run:
```bash
cd backend
python -c "from app.seed_data import seed_database; seed_database()"
```

---

## Environment Variables

### Backend (`.env`)
```
DATABASE_URL=sqlite:///./unisphere.db
SECRET_KEY=your-secret-key
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key (optional for mock mode)
```

### Frontend (`.env.local`)
```
BACKEND_URL=http://localhost:8000
NEXT_PUBLIC_ENABLE_SPLINE=false
```

---

## API Documentation

Full interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Version Information

- **UniSphere AI**: v1.0.0
- **Frontend**: Next.js 16.1.1
- **Backend**: FastAPI
- **Database**: SQLite (dev) / PostgreSQL (prod)

---

*Last Updated: January 2026*

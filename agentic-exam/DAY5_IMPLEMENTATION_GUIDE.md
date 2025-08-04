# 🎨 DAY 5 IMPLEMENTATION GUIDE - FRONTEND DEVELOPMENT

## 🎯 **DAY 5 OBJECTIVES**

**Goal:** Create a functional frontend that connects to our complete backend system  
**Framework:** Next.js 14 + TypeScript + Tailwind CSS  
**Focus:** Teacher and Student dashboards with core functionality

---

## 🚀 **STEP 1: SETUP & CONFIGURATION (30 minutes)**

### **1.1 Start Backend Server**
```bash
# Terminal 1: Start FastAPI backend
cd /Users/abubakarsaddiq/Desktop/FYP\ Pract\ copy/agentic-exam
python -m uvicorn backend.api.main:app --reload --port 8000

# Verify at http://localhost:8000/docs
```

### **1.2 Setup Frontend Environment**
```bash
# Terminal 2: Setup Next.js frontend
cd /Users/abubakarsaddiq/Desktop/FYP\ Pract\ copy/agentic-exam/nextjs-frontend

# Install dependencies
npm install

# Install additional packages for Day 5
npm install @tanstack/react-query axios react-hook-form @headlessui/react
npm install @types/node @types/react @types/react-dom

# Start development server
npm run dev
# Frontend will be at http://localhost:3000
```

---

## 🔧 **STEP 2: API CLIENT SETUP (45 minutes)**

### **2.1 Create API Configuration**
```typescript
// src/lib/api.ts
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token interceptor
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default apiClient;
```

### **2.2 Authentication Services**
```typescript
// src/services/auth.ts
import apiClient from '@/lib/api';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  role: 'teacher' | 'student';
  department_id: number;
}

export const authService = {
  async login(data: LoginRequest) {
    const response = await apiClient.post('/auth/login', data);
    return response.data;
  },

  async register(data: RegisterRequest) {
    const response = await apiClient.post('/auth/register', data);
    return response.data;
  },

  async getProfile() {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }
};
```

---

## 🎨 **STEP 3: CORE UI COMPONENTS (1.5 hours)**

### **3.1 Authentication Components**
```typescript
// src/components/auth/LoginForm.tsx
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { authService } from '@/services/auth';

export default function LoginForm() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await authService.login({ email, password });
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('refresh_token', response.refresh_token);
      router.push('/dashboard');
    } catch (error) {
      console.error('Login failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full space-y-8">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Agentic Exam System
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            Sign in to your account
          </p>
        </div>
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          <div className="rounded-md shadow-sm -space-y-px">
            <div>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="relative block w-full px-3 py-2 border border-gray-300 rounded-t-md placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="Email address"
              />
            </div>
            <div>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="relative block w-full px-3 py-2 border border-gray-300 rounded-b-md placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="Password"
              />
            </div>
          </div>

          <div>
            <button
              type="submit"
              disabled={loading}
              className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
            >
              {loading ? 'Signing in...' : 'Sign in'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
```

### **3.2 Dashboard Layout**
```typescript
// src/components/layout/DashboardLayout.tsx
'use client';

import { useState, useEffect } from 'react';
import { authService } from '@/services/auth';
import Sidebar from './Sidebar';
import Header from './Header';

interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
  department: string;
}

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const userData = await authService.getProfile();
        setUser(userData);
      } catch (error) {
        console.error('Failed to fetch user:', error);
        // Redirect to login
        window.location.href = '/login';
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <Sidebar user={user} />
      <div className="lg:pl-64">
        <Header user={user} />
        <main className="py-6">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
```

---

## 📚 **STEP 4: TEACHER DASHBOARD (2 hours)**

### **4.1 Exam Creation Interface**
```typescript
// src/components/teacher/ExamCreationWizard.tsx
'use client';

import { useState } from 'react';
import { examService } from '@/services/exams';

interface ExamRequest {
  subject: string;
  topics: string[];
  total_questions: number;
  difficulty_distribution: {
    easy: number;
    medium: number;
    hard: number;
  };
  duration_minutes: number;
  exam_type: string;
}

export default function ExamCreationWizard() {
  const [step, setStep] = useState(1);
  const [examData, setExamData] = useState<ExamRequest>({
    subject: '',
    topics: [],
    total_questions: 20,
    difficulty_distribution: {
      easy: 6,
      medium: 10,
      hard: 4
    },
    duration_minutes: 120,
    exam_type: 'final'
  });

  const subjects = [
    'Computer Science',
    'Artificial Intelligence',
    'Data Science',
    'Software Engineering',
    'Cyber Security',
    'Mathematics'
  ];

  const handleCreateExam = async () => {
    try {
      const response = await examService.generateExam(examData);
      console.log('Exam created:', response);
      // Redirect to exam preview
    } catch (error) {
      console.error('Failed to create exam:', error);
    }
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-900">Create New Exam</h2>
        <div className="mt-4">
          <div className="flex items-center">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center">
                <div className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${
                  step >= i ? 'bg-indigo-600 border-indigo-600 text-white' : 'border-gray-300 text-gray-500'
                }`}>
                  {i}
                </div>
                {i < 3 && <div className={`w-12 h-1 ${step > i ? 'bg-indigo-600' : 'bg-gray-300'}`} />}
              </div>
            ))}
          </div>
        </div>
      </div>

      {step === 1 && (
        <div className="space-y-6">
          <h3 className="text-lg font-medium">Basic Information</h3>
          <div>
            <label className="block text-sm font-medium text-gray-700">Subject</label>
            <select
              value={examData.subject}
              onChange={(e) => setExamData({ ...examData, subject: e.target.value })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="">Select a subject</option>
              {subjects.map((subject) => (
                <option key={subject} value={subject}>{subject}</option>
              ))}
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700">Topics (comma-separated)</label>
            <input
              type="text"
              placeholder="e.g., data_structures, algorithms"
              onChange={(e) => setExamData({ 
                ...examData, 
                topics: e.target.value.split(',').map(t => t.trim()) 
              })}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Total Questions</label>
              <input
                type="number"
                value={examData.total_questions}
                onChange={(e) => setExamData({ ...examData, total_questions: parseInt(e.target.value) })}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Duration (minutes)</label>
              <input
                type="number"
                value={examData.duration_minutes}
                onChange={(e) => setExamData({ ...examData, duration_minutes: parseInt(e.target.value) })}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>
          </div>
        </div>
      )}

      <div className="mt-8 flex justify-between">
        <button
          onClick={() => setStep(Math.max(1, step - 1))}
          disabled={step === 1}
          className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300 disabled:opacity-50"
        >
          Previous
        </button>
        
        {step < 3 ? (
          <button
            onClick={() => setStep(step + 1)}
            className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700"
          >
            Next
          </button>
        ) : (
          <button
            onClick={handleCreateExam}
            className="px-4 py-2 text-sm font-medium text-white bg-green-600 rounded-md hover:bg-green-700"
          >
            Create Exam
          </button>
        )}
      </div>
    </div>
  );
}
```

---

## 👨‍🎓 **STEP 5: STUDENT DASHBOARD (1.5 hours)**

### **5.1 Available Exams List**
```typescript
// src/components/student/AvailableExams.tsx
'use client';

import { useState, useEffect } from 'react';
import { examService } from '@/services/exams';

interface Exam {
  id: string;
  title: string;
  subject: string;
  duration_minutes: number;
  total_questions: number;
  status: string;
  created_at: string;
}

export default function AvailableExams() {
  const [exams, setExams] = useState<Exam[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchExams = async () => {
      try {
        const response = await examService.getAvailableExams();
        setExams(response.data);
      } catch (error) {
        console.error('Failed to fetch exams:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchExams();
  }, []);

  if (loading) {
    return <div className="text-center py-8">Loading exams...</div>;
  }

  return (
    <div className="bg-white shadow rounded-lg">
      <div className="px-6 py-4 border-b border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900">Available Exams</h2>
      </div>
      
      <div className="divide-y divide-gray-200">
        {exams.map((exam) => (
          <div key={exam.id} className="px-6 py-4 hover:bg-gray-50">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-medium text-gray-900">{exam.title}</h3>
                <p className="text-sm text-gray-600">{exam.subject}</p>
                <div className="mt-2 flex items-center space-x-4 text-sm text-gray-500">
                  <span>⏱️ {exam.duration_minutes} minutes</span>
                  <span>📝 {exam.total_questions} questions</span>
                  <span className={`px-2 py-1 rounded-full text-xs ${
                    exam.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                  }`}>
                    {exam.status}
                  </span>
                </div>
              </div>
              
              <button
                onClick={() => window.location.href = `/exam/${exam.id}`}
                disabled={exam.status !== 'active'}
                className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Start Exam
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
```

---

## 📊 **STEP 6: TESTING & INTEGRATION (1 hour)**

### **6.1 Test API Connections**
```typescript
// Test in browser console or create test page
const testAPI = async () => {
  try {
    // Test health endpoint
    const health = await fetch('http://localhost:8000/health');
    console.log('Health:', await health.json());
    
    // Test questions endpoint (will need auth)
    const questions = await fetch('http://localhost:8000/questions/');
    console.log('Questions status:', questions.status);
    
    console.log('✅ API endpoints accessible');
  } catch (error) {
    console.error('❌ API connection failed:', error);
  }
};
```

### **6.2 End-to-End Flow Test**
1. Register a test user
2. Login with credentials
3. Create an exam (teacher role)
4. View available exams (student role)
5. Export exam to PDF

---

## 📈 **DAY 5 SUCCESS METRICS**

### **Must-Have Features ✅**
- [ ] User authentication (login/register)
- [ ] Teacher dashboard with exam creation
- [ ] Student dashboard with exam list
- [ ] API integration working
- [ ] Basic responsive design

### **Nice-to-Have Features 🎯**
- [ ] Real-time exam taking interface
- [ ] PDF preview functionality
- [ ] Question bank management
- [ ] User profile management

---

## 🚀 **DAY 6 PREPARATION**

### **Next Steps**
- Exam taking interface with timer
- Question navigation
- Auto-save functionality
- Results display
- Advanced UI/UX improvements

### **Technical Debt**
- Error handling improvements
- Loading state optimizations
- Form validation enhancements
- Mobile responsiveness

---

## 📞 **SUPPORT & DEBUGGING**

### **Common Issues**
1. **API Connection Failed**
   - Ensure backend server is running on port 8000
   - Check CORS settings in FastAPI
   - Verify API_BASE_URL in frontend

2. **Authentication Issues**
   - Check JWT token storage
   - Verify token expiration
   - Ensure proper headers in requests

3. **Build Issues**
   - Clear Next.js cache: `npm run build`
   - Check TypeScript errors
   - Verify all dependencies installed

### **Resources**
- Backend API Documentation: `http://localhost:8000/docs`
- Frontend Dev Server: `http://localhost:3000`
- Project Documentation: `docs/`

---

**🎯 Day 5 Goal: Functional frontend connecting to our complete backend system!**

# 🚀 OptiCare AI - Quick Reference Card

## ⚡ Quick Start (3 Steps)

### 1️⃣ Get Supabase Key
```
Dashboard → Settings → API → Copy "anon public" key
```

### 2️⃣ Update .env
```bash
# Edit: backend/.env
SUPABASE_KEY=your-actual-key-here
```

### 3️⃣ Run Migration & Start
```bash
# In Supabase SQL Editor:
Run: database/migrations/001_initial_schema.sql

# In terminal:
cd backend
.\start.bat
```

---

## 🔑 Default Login

```
Email: dr.kazi@opticare.com
Password: OptiCare@2026
```

---

## 📍 Important URLs

| Service | URL |
|---------|-----|
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Supabase | https://supabase.com/dashboard |

---

## 📂 Key Files

| File | Purpose |
|------|---------|
| `SETUP_GUIDE.md` | Step-by-step setup |
| `API_REFERENCE.md` | API documentation |
| `SUMMARY.md` | Complete overview |
| `backend/.env` | Configuration |
| `backend/start.bat` | Start server |

---

## 🔌 Test Endpoints

### 1. Login
```http
POST http://localhost:8000/api/auth/login
{
  "email": "dr.kazi@opticare.com",
  "password": "OptiCare@2026"
}
```

### 2. Get Current User
```http
GET http://localhost:8000/api/auth/me
Authorization: Bearer <your-token>
```

### 3. List Clinics
```http
GET http://localhost:8000/api/clinics
Authorization: Bearer <your-token>
```

---

## 🎯 Core Features

✅ JWT Authentication
✅ Schedule Conflict Detection
✅ Nearest Clinic AI
✅ Auto SMS Notifications
✅ Distance Calculation
✅ Google Maps Links

---

## 📊 What's Done

- ✅ Backend: 100%
- ⏳ Frontend: 0%
- ⏳ Integration: 0%

**Next: Build React Frontend**

---

## 🆘 Troubleshooting

**Backend won't start?**
→ Check `.env` has Supabase key

**Login fails?**
→ Run database migration

**Can't access Swagger?**
→ Check backend is running on port 8000

---

## 📞 Need Help?

1. Check `SETUP_GUIDE.md`
2. Check `API_REFERENCE.md`
3. Check `SUMMARY.md`
4. Ask me! 😊

---

**You're ready to test! Follow SETUP_GUIDE.md** 🚀

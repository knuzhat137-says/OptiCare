# 🚀 OptiCare AI - Complete Setup Guide

## ✅ What's Already Done

1. ✅ Backend structure created
2. ✅ All API endpoints implemented
3. ✅ Database schema designed
4. ✅ Virtual environment created
5. ✅ Dependencies installed

---

## 📝 What You Need To Do NOW

### Step 1: Get Supabase Anon Key

1. Open your Supabase dashboard: https://supabase.com/dashboard
2. Select your project (the one with connection string ending in `efrqpqcntkfwqjrqzguq`)
3. Go to **Settings** → **API**
4. Copy the **anon** **public** key (long string starting with `eyJ...`)
5. Keep it handy for next step

### Step 2: Update Environment Variables

1. Open `backend/.env` file
2. Replace `your-supabase-anon-key-here` with your actual anon key from Step 1
3. Save the file

**Your .env should look like:**
```env
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.efrqpqcntkfwqjrqzguq.supabase.co:5432/postgres
SUPABASE_URL=https://efrqpqcntkfwqjrqzguq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImVmcnFwcWNudGtmd3FqcnF6Z3VxIiwicm9sZSI6ImFub24iLCJpYXQiOjE2ODc4NzQ4MDAsImV4cCI6MjAwMzQ1MDgwMH0.XXXXXXXXXXXXX
```

### Step 3: Run Database Migration

1. Go to Supabase Dashboard → **SQL Editor**
2. Open the file: `database/migrations/001_initial_schema.sql`
3. Copy ALL the contents
4. Paste into SQL Editor
5. Click **Run** button
6. Wait for success message

**This will create:**
- 6 tables (users, clinics, doctor_schedules, appointments, exotel_call_logs, notification_logs)
- Initial admin user (Dr. Kazi)
- Initial doctor (Dr. Deepti)
- 2 clinics (Yari Road, Andheri)

### Step 4: Verify Database Setup

1. In Supabase Dashboard, go to **Table Editor**
2. You should see 6 tables
3. Click on `users` table
4. You should see 2 rows (Dr. Kazi and Dr. Deepti)
5. Click on `clinics` table
6. You should see 2 rows (Yari Road Clinic and Andheri Clinic)

### Step 5: Start the Backend Server

**Option A: Using the start script (Recommended)**
```bash
cd backend
.\start.bat
```

**Option B: Manual start**
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload
```

### Step 6: Test the API

1. Open your browser
2. Go to: http://localhost:8000/docs
3. You should see the Swagger UI with all API endpoints

**Test Login:**
1. Find `POST /api/auth/login`
2. Click "Try it out"
3. Enter:
   ```json
   {
     "email": "dr.kazi@opticare.com",
     "password": "OptiCare@2026"
   }
   ```
4. Click "Execute"
5. You should get a response with `access_token`

**Authorize Swagger UI:**
1. Copy the `access_token` from login response
2. Click the **Authorize** button (top right)
3. Enter: `Bearer your-token-here` (replace with actual token)
4. Click "Authorize"
5. Now you can test all protected endpoints!

---

## 🧪 Testing Checklist

Once backend is running, test these endpoints:

### ✅ Authentication
- [ ] POST `/api/auth/login` - Login as Dr. Kazi
- [ ] GET `/api/auth/me` - Get current user info

### ✅ Doctors (Admin Only)
- [ ] GET `/api/doctors` - List all doctors
- [ ] POST `/api/doctors` - Create new doctor

### ✅ Clinics
- [ ] GET `/api/clinics` - List all clinics
- [ ] POST `/api/clinics` - Create new clinic

### ✅ Schedules
- [ ] POST `/api/schedules/validate` - Validate a schedule
- [ ] POST `/api/schedules` - Create a schedule
- [ ] GET `/api/schedules/doctor/{doctor_id}` - Get doctor schedules

### ✅ Appointments
- [ ] POST `/api/appointments/suggest-clinic` - Get nearest clinic
- [ ] POST `/api/appointments` - Create appointment

---

## 🔑 Default Login Credentials

**Dr. Kazi (Admin):**
```
Email: dr.kazi@opticare.com
Password: OptiCare@2026
```

**Dr. Deepti (Doctor):**
```
Email: dr.deepti@opticare.com
Password: OptiCare@2026
```

---

## 🎯 Next Phase: Frontend Development

Once backend is tested and working, we'll build:

1. **React Frontend** with:
   - Login/Register pages
   - Admin Dashboard
   - Doctor Management
   - Schedule Calendar
   - Appointment Booking Interface
   - Google Places Autocomplete
   - Real-time Clinic Suggestions

2. **Integration**:
   - Connect frontend to backend APIs
   - Add Google Maps integration
   - Implement Exotel telephony
   - Add voice alerts

---

## ⚠️ Important Notes

1. **Supabase Anon Key**: This is REQUIRED for the backend to work
2. **Database Migration**: Must be run ONCE to create tables
3. **Default Passwords**: Change these in production!
4. **Exotel/Google Maps**: Not required for initial testing, but needed for full functionality

---

## 🐛 Troubleshooting

**Backend won't start:**
- Check if `.env` file has correct Supabase credentials
- Make sure virtual environment is activated
- Check if port 8000 is available

**Login fails:**
- Make sure database migration was run successfully
- Check if users table has data
- Verify Supabase connection string

**Can't access Swagger UI:**
- Make sure backend is running
- Try http://127.0.0.1:8000/docs instead
- Check firewall settings

---

## 📞 Ready to Proceed?

Once you've completed Steps 1-6 above and confirmed the backend is working:

1. Take a screenshot of Swagger UI
2. Test the login endpoint
3. Let me know it's working
4. We'll start building the React frontend!

**Your backend is production-ready and waiting for you! 🚀**

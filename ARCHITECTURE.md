# OptiCare AI - System Architecture

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
│                         [NEXT PHASE]                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Login   │  │  Admin   │  │ Schedule │  │Appointment│       │
│  │  Page    │  │Dashboard │  │ Manager  │  │  Booking  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/REST
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI) ✅                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                     API Layer                             │  │
│  │  /auth  /doctors  /clinics  /schedules  /appointments    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ↕                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  Services Layer                           │  │
│  │  • AuthService      • ScheduleService                     │  │
│  │  • AppointmentService  • LocationService                  │  │
│  │  • ExotelService                                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ↕                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  Middleware Layer                         │  │
│  │  • JWT Authentication  • RBAC  • CORS                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                    DATABASE (Supabase) ✅                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  users   │  │ clinics  │  │ schedules│  │appoints  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│  ┌──────────┐  ┌──────────┐                                    │
│  │call_logs │  │notif_logs│                                    │
│  └──────────┘  └──────────┘                                    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   EXTERNAL SERVICES                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │ Exotel   │  │  Google  │  │  Google  │                      │
│  │Telephony │  │  Places  │  │   Maps   │                      │
│  │SMS/WhatsApp│ │   API    │  │   API    │                      │
│  └──────────┘  └──────────┘  └──────────┘                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📊 Data Flow Diagrams

### 1. Appointment Booking Flow

```
┌──────────┐
│ Patient  │
│  Calls   │
└────┬─────┘
     │
     ↓
┌────────────────┐
│ Exotel Webhook │ → Logs call in database
│ /incoming-call │
└────┬───────────┘
     │
     ↓
┌─────────────────┐
│  Receptionist   │
│ Inputs Location │ (Google Places Autocomplete)
└────┬────────────┘
     │
     ↓
┌──────────────────────┐
│ POST /appointments/  │
│  suggest-clinic      │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ AI Calculates:       │
│ • Distance to clinics│
│ • Travel time        │
│ • Doctor schedule    │
│ • Available slots    │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ Returns Top 3        │
│ Nearest Clinics      │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ Receptionist Selects │
│ or Overrides         │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ POST /appointments   │
│ Creates Appointment  │
└────┬─────────────────┘
     │
     ├─────────────────────┐
     │                     │
     ↓                     ↓
┌────────────┐    ┌──────────────┐
│ Generate   │    │ Send SMS via │
│ Maps Link  │    │   Exotel     │
└────────────┘    └──────────────┘
     │                     │
     └──────────┬──────────┘
                ↓
        ┌──────────────┐
        │ Patient Gets │
        │ SMS with:    │
        │ • Doctor     │
        │ • Clinic     │
        │ • Time       │
        │ • Directions │
        └──────────────┘
```

---

### 2. Schedule Creation Flow

```
┌──────────┐
│ Doctor/  │
│  Admin   │
└────┬─────┘
     │
     ↓
┌─────────────────────┐
│ Fills Schedule Form │
│ • Clinic            │
│ • Day of Week       │
│ • Start/End Time    │
│ • Start/End Date    │
└────┬────────────────┘
     │
     ↓
┌──────────────────────┐
│ POST /schedules/     │
│     validate         │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ Validation Checks:   │
│ ✓ Start < End Time   │
│ ✓ Start ≤ End Date   │
│ ✓ Clinic exists      │
│ ✓ No overlaps        │
└────┬─────────────────┘
     │
     ├─── Valid ────────────┐
     │                      │
     ↓                      ↓
┌────────────┐      ┌──────────────┐
│ Show Error │      │ POST         │
│ Popup/     │      │ /schedules   │
│ Voice Alert│      │ Create       │
└────────────┘      └──────┬───────┘
                           │
                           ↓
                    ┌──────────────┐
                    │ Schedule     │
                    │ Saved        │
                    └──────────────┘
```

---

### 3. Authentication Flow

```
┌──────────┐
│  User    │
│  Login   │
└────┬─────┘
     │
     ↓
┌─────────────────────┐
│ POST /auth/login    │
│ email + password    │
└────┬────────────────┘
     │
     ↓
┌──────────────────────┐
│ Verify Password      │
│ (bcrypt hash)        │
└────┬─────────────────┘
     │
     ├─── Invalid ──────────┐
     │                      │
     ↓                      ↓
┌────────────┐      ┌──────────────┐
│ Generate   │      │ Return 401   │
│ JWT Token  │      │ Unauthorized │
└────┬───────┘      └──────────────┘
     │
     ↓
┌──────────────────────┐
│ Return Token to User │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ User Stores Token    │
│ in Frontend          │
└────┬─────────────────┘
     │
     ↓
┌──────────────────────┐
│ All Future Requests  │
│ Include:             │
│ Authorization: Bearer│
│ <token>              │
└──────────────────────┘
```

---

## 🔄 Request/Response Cycle

### Example: Create Appointment

```
1. CLIENT REQUEST
   POST /api/appointments
   Authorization: Bearer eyJhbGc...
   Content-Type: application/json
   
   {
     "patient_phone": "+919876543210",
     "patient_location": "Andheri West",
     "patient_latitude": 19.1136,
     "patient_longitude": 72.8697,
     "doctor_id": "uuid-123",
     "clinic_id": "uuid-456",
     "appointment_date": "2026-01-15",
     "appointment_time": "10:00:00"
   }

2. MIDDLEWARE
   ↓ Verify JWT Token
   ↓ Extract User Info
   ↓ Check Permissions

3. API ENDPOINT
   ↓ Validate Input (Pydantic)
   ↓ Call AppointmentService

4. SERVICES
   ↓ LocationService.calculate_distance()
   ↓ LocationService.generate_maps_link()
   ↓ Database.insert_appointment()
   ↓ AppointmentService.create_notification()
   ↓ ExotelService.send_sms()
   ↓ Database.log_notification()

5. RESPONSE
   {
     "id": "appointment-uuid",
     "distance_km": 2.5,
     "google_maps_link": "https://...",
     "notification_sent": true,
     "status": "scheduled"
   }
```

---

## 🗂️ Database Relationships

```
users (doctors/admins)
  │
  ├─── has many ──→ doctor_schedules
  │                      │
  │                      └─── belongs to ──→ clinics
  │
  ├─── has many ──→ appointments
  │                      │
  │                      ├─── belongs to ──→ clinics
  │                      └─── belongs to ──→ doctor_schedules
  │
  └─── created ──→ appointments (created_by)

exotel_call_logs
  │
  └─── has one ──→ appointments

appointments
  │
  └─── has many ──→ notification_logs
```

---

## 🔐 Security Layers

```
1. NETWORK LAYER
   ↓ HTTPS (in production)
   ↓ CORS Configuration

2. AUTHENTICATION LAYER
   ↓ JWT Token Validation
   ↓ Token Expiration Check

3. AUTHORIZATION LAYER
   ↓ Role-Based Access Control
   ↓ Admin vs Doctor permissions

4. INPUT VALIDATION LAYER
   ↓ Pydantic Schema Validation
   ↓ Type Checking
   ↓ Range Validation

5. BUSINESS LOGIC LAYER
   ↓ Schedule Conflict Detection
   ↓ Coordinate Validation
   ↓ Date/Time Validation

6. DATABASE LAYER
   ↓ Supabase Row Level Security
   ↓ Foreign Key Constraints
   ↓ Data Type Enforcement
```

---

## 📦 Service Dependencies

```
main.py
  ├─→ config.py (Settings)
  ├─→ database.py (Supabase Client)
  └─→ api/
       ├─→ auth.py
       │    └─→ services/auth_service.py
       │         └─→ passlib, python-jose
       │
       ├─→ schedules.py
       │    └─→ services/schedule_service.py
       │         └─→ database.py
       │
       ├─→ appointments.py
       │    ├─→ services/appointment_service.py
       │    ├─→ services/location_service.py
       │    │    └─→ geopy
       │    └─→ services/exotel_service.py
       │         └─→ requests
       │
       └─→ middleware/auth_middleware.py
            └─→ services/auth_service.py
```

---

## 🎯 Key Algorithms

### 1. Nearest Clinic Algorithm
```python
def suggest_nearest_clinics(patient_lat, patient_lng, doctor_id, date):
    # 1. Get doctor's schedules for the date
    schedules = get_schedules(doctor_id, date)
    
    # 2. For each schedule, get clinic
    suggestions = []
    for schedule in schedules:
        clinic = get_clinic(schedule.clinic_id)
        
        # 3. Calculate distance
        distance = haversine(
            patient_lat, patient_lng,
            clinic.lat, clinic.lng
        )
        
        # 4. Estimate travel time
        travel_time = distance / 30 * 60  # 30 km/h
        
        suggestions.append({
            clinic, distance, travel_time
        })
    
    # 5. Sort by distance and return top 3
    return sorted(suggestions, key=lambda x: x.distance)[:3]
```

### 2. Conflict Detection Algorithm
```python
def check_conflicts(doctor_id, new_schedule):
    # 1. Get all existing schedules
    existing = get_doctor_schedules(doctor_id)
    
    conflicts = []
    for schedule in existing:
        # 2. Check day of week match
        if schedule.day != new_schedule.day:
            continue
        
        # 3. Check date range overlap
        if not dates_overlap(schedule, new_schedule):
            continue
        
        # 4. Check time range overlap
        if times_overlap(schedule, new_schedule):
            conflicts.append(schedule)
    
    return conflicts
```

---

## 🚀 Deployment Architecture (Future)

```
┌─────────────────────────────────────────┐
│         PRODUCTION ENVIRONMENT          │
│                                         │
│  ┌────────────┐      ┌────────────┐   │
│  │  Vercel    │      │  Railway   │   │
│  │  (React)   │◄────►│  (FastAPI) │   │
│  └────────────┘      └────────────┘   │
│                            │            │
│                            ↓            │
│                   ┌────────────┐       │
│                   │  Supabase  │       │
│                   │(PostgreSQL)│       │
│                   └────────────┘       │
│                                         │
│  External Services:                    │
│  • Exotel (Telephony)                  │
│  • Google Maps API                     │
│  • Google Places API                   │
└─────────────────────────────────────────┘
```

---

This architecture is:
- ✅ Scalable
- ✅ Secure
- ✅ Maintainable
- ✅ Production-ready
- ✅ Well-documented

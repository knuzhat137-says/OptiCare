# OptiCare AI - Detailed Implementation Plan

## Project Overview
A smart appointment scheduling assistant for an eye hospital with telephony integration (Exotel), location-based clinic suggestions, and automated SMS/WhatsApp notifications.

---

## Tech Stack
- **Frontend**: React.js
- **Backend**: Python FastAPI
- **Database**: Supabase (PostgreSQL)
- **Telephony**: Exotel API
- **Location Services**: Google Places API, Google Maps API
- **Notifications**: Exotel SMS/WhatsApp API

---

## Phase 1: Database Schema Design

### Tables Required

#### 1. `users` (Doctors & Admins)
```sql
- id (UUID, PK)
- email (VARCHAR, UNIQUE)
- password_hash (VARCHAR)
- full_name (VARCHAR)
- phone (VARCHAR)
- role (ENUM: 'admin', 'doctor')
- is_admin (BOOLEAN)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 2. `clinics`
```sql
- id (UUID, PK)
- name (VARCHAR)
- address (TEXT)
- latitude (DECIMAL)
- longitude (DECIMAL)
- clinic_type (ENUM: 'own', 'temporary')
- doctor_id (UUID, FK -> users.id, nullable for own clinics)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 3. `doctor_schedules`
```sql
- id (UUID, PK)
- doctor_id (UUID, FK -> users.id)
- clinic_id (UUID, FK -> clinics.id)
- day_of_week (ENUM: 'monday', 'tuesday', ..., 'sunday')
- start_time (TIME)
- end_time (TIME)
- start_date (DATE)
- end_date (DATE)
- is_active (BOOLEAN)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
- CONSTRAINT: start_time < end_time
- CONSTRAINT: start_date <= end_date
```

#### 4. `appointments`
```sql
- id (UUID, PK)
- patient_phone (VARCHAR)
- patient_name (VARCHAR, nullable initially)
- patient_location (TEXT)
- patient_latitude (DECIMAL)
- patient_longitude (DECIMAL)
- doctor_id (UUID, FK -> users.id)
- clinic_id (UUID, FK -> clinics.id)
- schedule_id (UUID, FK -> doctor_schedules.id)
- appointment_date (DATE)
- appointment_time (TIME)
- distance_km (DECIMAL)
- status (ENUM: 'scheduled', 'confirmed', 'cancelled', 'completed')
- exotel_call_sid (VARCHAR, nullable)
- notification_sent (BOOLEAN)
- google_maps_link (TEXT)
- created_by (UUID, FK -> users.id, nullable for receptionist)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 5. `exotel_call_logs`
```sql
- id (UUID, PK)
- call_sid (VARCHAR, UNIQUE)
- caller_phone (VARCHAR)
- call_status (VARCHAR)
- call_duration (INTEGER)
- appointment_id (UUID, FK -> appointments.id, nullable)
- webhook_payload (JSONB)
- created_at (TIMESTAMP)
```

#### 6. `notification_logs`
```sql
- id (UUID, PK)
- appointment_id (UUID, FK -> appointments.id)
- phone_number (VARCHAR)
- message_type (ENUM: 'sms', 'whatsapp', 'voice')
- message_content (TEXT)
- exotel_response (JSONB)
- status (ENUM: 'sent', 'failed', 'pending')
- created_at (TIMESTAMP)
```

---

## Phase 2: Backend API Development (FastAPI)

### Directory Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── clinic.py
│   │   ├── schedule.py
│   │   ├── appointment.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── clinic.py
│   │   ├── schedule.py
│   │   ├── appointment.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── doctors.py
│   │   ├── clinics.py
│   │   ├── schedules.py
│   │   ├── appointments.py
│   │   ├── exotel_webhooks.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── schedule_service.py
│   │   ├── appointment_service.py
│   │   ├── location_service.py
│   │   ├── exotel_service.py
│   │   ├── notification_service.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── validators.py
│   │   ├── distance_calculator.py
│   │   ├── schedule_validator.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── auth_middleware.py
├── requirements.txt
├── .env.example
└── README.md
```

### Core API Endpoints

#### Authentication & User Management
- `POST /api/auth/register` - Register new doctor (admin only)
- `POST /api/auth/login` - Login (returns JWT)
- `GET /api/auth/me` - Get current user
- `GET /api/doctors` - List all doctors (admin only)
- `PUT /api/doctors/{id}` - Update doctor details

#### Clinic Management
- `POST /api/clinics` - Create clinic (admin only)
- `GET /api/clinics` - List all clinics
- `GET /api/clinics/{id}` - Get clinic details
- `PUT /api/clinics/{id}` - Update clinic
- `DELETE /api/clinics/{id}` - Delete clinic (admin only)

#### Schedule Management
- `POST /api/schedules` - Create schedule (doctor/admin)
- `GET /api/schedules/doctor/{doctor_id}` - Get doctor schedules
- `PUT /api/schedules/{id}` - Update schedule (minor edits)
- `DELETE /api/schedules/{id}` - Delete schedule
- `POST /api/schedules/validate` - Validate schedule (check overlaps)

#### Appointment Management
- `POST /api/appointments` - Create appointment
- `GET /api/appointments` - List appointments (with filters)
- `GET /api/appointments/{id}` - Get appointment details
- `PUT /api/appointments/{id}` - Update appointment
- `DELETE /api/appointments/{id}` - Cancel appointment
- `POST /api/appointments/suggest-clinic` - Get nearest clinic suggestion

#### Exotel Integration
- `POST /api/exotel/incoming-call` - Webhook for incoming calls
- `POST /api/exotel/call-status` - Webhook for call status updates

#### Location Services
- `POST /api/location/geocode` - Convert address to lat/lng
- `POST /api/location/nearest-clinic` - Find nearest clinic

---

## Phase 3: Frontend Development (React)

### Directory Structure
```
frontend/
├── public/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Navbar.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Button.jsx
│   │   │   ├── Input.jsx
│   │   │   ├── Modal.jsx
│   │   │   ├── Alert.jsx
│   │   │   ├── LoadingSpinner.jsx
│   │   ├── auth/
│   │   │   ├── LoginForm.jsx
│   │   │   ├── RegisterForm.jsx
│   │   ├── doctors/
│   │   │   ├── DoctorList.jsx
│   │   │   ├── DoctorForm.jsx
│   │   │   ├── DoctorCard.jsx
│   │   ├── clinics/
│   │   │   ├── ClinicList.jsx
│   │   │   ├── ClinicForm.jsx
│   │   │   ├── ClinicCard.jsx
│   │   ├── schedules/
│   │   │   ├── ScheduleCalendar.jsx
│   │   │   ├── ScheduleForm.jsx
│   │   │   ├── ScheduleList.jsx
│   │   │   ├── ScheduleValidator.jsx
│   │   ├── appointments/
│   │   │   ├── AppointmentForm.jsx
│   │   │   ├── AppointmentList.jsx
│   │   │   ├── AppointmentCard.jsx
│   │   │   ├── ClinicSuggestion.jsx
│   │   │   ├── LocationInput.jsx
│   │   ├── admin/
│   │   │   ├── AdminDashboard.jsx
│   │   │   ├── DoctorManagement.jsx
│   │   │   ├── ScheduleOverview.jsx
│   │   │   ├── AppointmentOverview.jsx
│   ├── pages/
│   │   ├── LoginPage.jsx
│   │   ├── DashboardPage.jsx
│   │   ├── DoctorsPage.jsx
│   │   ├── ClinicsPage.jsx
│   │   ├── SchedulesPage.jsx
│   │   ├── AppointmentsPage.jsx
│   │   ├── AdminPage.jsx
│   ├── services/
│   │   ├── api.js
│   │   ├── authService.js
│   │   ├── doctorService.js
│   │   ├── clinicService.js
│   │   ├── scheduleService.js
│   │   ├── appointmentService.js
│   ├── context/
│   │   ├── AuthContext.jsx
│   │   ├── NotificationContext.jsx
│   ├── hooks/
│   │   ├── useAuth.js
│   │   ├── useNotification.js
│   │   ├── useGeolocation.js
│   ├── utils/
│   │   ├── validators.js
│   │   ├── formatters.js
│   │   ├── constants.js
│   ├── App.jsx
│   ├── index.jsx
│   ├── index.css
├── package.json
├── .env.example
└── README.md
```

### Key Features to Implement

#### 1. Authentication System
- Login/Logout
- JWT token management
- Role-based access control (Admin vs Doctor)
- Protected routes

#### 2. Doctor Management (Admin Only)
- Create new doctor accounts
- Assign admin privileges
- View all doctors
- Edit doctor details

#### 3. Clinic Management
- Create/Edit/Delete clinics
- Mark clinics as "own" or "temporary"
- Associate clinics with doctors
- Display clinic locations on map

#### 4. Schedule Management
- Monthly schedule creation interface
- Time slot picker
- Clinic selector
- Schedule validation (overlaps, missing fields)
- Visual calendar view
- Error popups for invalid schedules
- Voice alerts for critical errors

#### 5. Appointment Booking Interface
- Incoming call handler (Exotel integration)
- Patient location input (Google Places Autocomplete)
- Doctor selection
- Nearest clinic suggestion display
- Manual clinic override option
- Appointment confirmation
- Automatic SMS/WhatsApp sending

#### 6. Admin Dashboard
- Overview of all doctors
- Schedule overview (calendar view)
- Appointment list (filterable)
- Real-time statistics
- Edit capabilities

---

## Phase 4: Core Services Implementation

### 1. Schedule Validation Service
**Purpose**: Ensure schedules are valid before saving

**Validations**:
- Start time < End time
- Start date <= End date
- No overlapping schedules for same doctor
- All required fields present (clinic, location, times)
- Location has valid lat/lng

**Error Handling**:
- Return structured error messages
- Trigger voice alerts for critical errors
- Show error popup in UI

### 2. Location Service
**Purpose**: Handle geocoding and distance calculations

**Features**:
- Google Places Autocomplete integration
- Convert address to lat/lng
- Calculate distance between two points (Haversine formula)
- Find nearest clinic based on patient location

**Algorithm for Nearest Clinic**:
```python
def find_nearest_clinic(patient_lat, patient_lng, doctor_id, requested_date):
    # 1. Get all active schedules for doctor on requested_date
    # 2. Get associated clinics with lat/lng
    # 3. Calculate distance for each clinic
    # 4. Sort by distance
    # 5. Return top 3 suggestions with distances
```

### 3. Exotel Integration Service
**Purpose**: Handle incoming calls and send notifications

**Features**:
- Webhook handler for incoming calls
- Extract caller phone number
- Log call details
- Send SMS via Exotel API
- Send WhatsApp via Exotel API
- Voice message generation (optional)

**Exotel API Endpoints to Use**:
- Incoming Call Webhook (configured in Exotel dashboard)
- SMS API: `POST https://api.exotel.com/v1/Accounts/{sid}/Sms/send`
- WhatsApp API: `POST https://api.exotel.com/v1/Accounts/{sid}/Messages`

### 4. Notification Service
**Purpose**: Generate and send appointment notifications

**Message Template**:
```
Dear Patient,

Your appointment has been confirmed:

Doctor: Dr. {doctor_name}
Clinic: {clinic_name}
Address: {clinic_address}
Date: {appointment_date}
Time: {appointment_time}

Directions: {google_maps_link}

Thank you for choosing OptiCare!
```

**Google Maps Link Format**:
```
https://www.google.com/maps/dir/?api=1&destination={latitude},{longitude}
```

### 5. Appointment Service
**Purpose**: Handle appointment creation and management

**Workflow**:
1. Receive incoming call (Exotel webhook)
2. Get caller phone number
3. Receptionist inputs patient location
4. AI suggests nearest clinic
5. Receptionist confirms or overrides
6. Create appointment record
7. Generate Google Maps link
8. Send SMS/WhatsApp notification
9. Log notification

---

## Phase 5: AI/Logic Components

### 1. Schedule Conflict Detector
**Input**: New schedule entry
**Output**: List of conflicts (if any)

**Logic**:
```python
def detect_conflicts(doctor_id, new_schedule):
    existing_schedules = get_doctor_schedules(doctor_id)
    conflicts = []
    
    for existing in existing_schedules:
        # Check date overlap
        if dates_overlap(new_schedule, existing):
            # Check time overlap
            if times_overlap(new_schedule, existing):
                conflicts.append(existing)
    
    return conflicts
```

### 2. Clinic Suggestion Engine
**Input**: Patient location, doctor ID, requested date/time
**Output**: Ranked list of clinic suggestions

**Logic**:
```python
def suggest_clinics(patient_lat, patient_lng, doctor_id, requested_datetime):
    # Get doctor's active schedules for the date
    schedules = get_active_schedules(doctor_id, requested_datetime.date())
    
    suggestions = []
    for schedule in schedules:
        clinic = get_clinic(schedule.clinic_id)
        distance = calculate_distance(
            patient_lat, patient_lng,
            clinic.latitude, clinic.longitude
        )
        
        suggestions.append({
            'clinic': clinic,
            'schedule': schedule,
            'distance_km': distance,
            'travel_time_mins': estimate_travel_time(distance)
        })
    
    # Sort by distance
    suggestions.sort(key=lambda x: x['distance_km'])
    
    return suggestions[:3]  # Top 3 suggestions
```

### 3. Voice Alert Generator
**Input**: Error type, context
**Output**: Voice message text

**Examples**:
- "Please provide valid start and end times and ensure no overlap."
- "Schedule saved successfully. Appointment confirmed for {date} at {time}."
- "Warning: Missing clinic location. Please add valid address."

---

## Phase 6: Integration Points

### 1. Exotel Webhook Configuration
**Incoming Call Webhook URL**: `https://your-domain.com/api/exotel/incoming-call`

**Webhook Payload** (from Exotel):
```json
{
  "CallSid": "unique-call-id",
  "From": "+919876543210",
  "To": "+911234567890",
  "CallStatus": "in-progress",
  "Direction": "inbound"
}
```

**Backend Handler**:
- Extract caller phone number
- Log call in database
- Return TwiML/instructions to Exotel (if needed)

### 2. Google Places Autocomplete
**Frontend Integration**:
```javascript
import { Autocomplete } from '@react-google-maps/api';

<Autocomplete
  onPlaceChanged={handlePlaceSelect}
>
  <input type="text" placeholder="Enter patient location" />
</Autocomplete>
```

**Extract lat/lng**:
```javascript
const handlePlaceSelect = () => {
  const place = autocomplete.getPlace();
  const lat = place.geometry.location.lat();
  const lng = place.geometry.location.lng();
  // Send to backend
};
```

### 3. SMS/WhatsApp via Exotel
**Backend Service**:
```python
import requests

def send_sms(phone_number, message):
    url = f"https://api.exotel.com/v1/Accounts/{EXOTEL_SID}/Sms/send"
    auth = (EXOTEL_API_KEY, EXOTEL_API_TOKEN)
    
    data = {
        'From': EXOTEL_SENDER_ID,
        'To': phone_number,
        'Body': message
    }
    
    response = requests.post(url, auth=auth, data=data)
    return response.json()
```

---

## Phase 7: Security & Validation

### 1. Authentication
- JWT tokens with expiration
- Password hashing (bcrypt)
- Role-based access control
- Secure password requirements

### 2. Input Validation
- Validate all user inputs (frontend + backend)
- Sanitize data before database insertion
- Prevent SQL injection (use Supabase ORM)
- Validate phone numbers (E.164 format)
- Validate dates/times

### 3. API Security
- CORS configuration
- Rate limiting
- API key validation for Exotel webhooks
- HTTPS only in production

### 4. Data Privacy
- Encrypt sensitive data
- HIPAA compliance considerations (patient data)
- Secure storage of API keys (environment variables)
- Audit logs for admin actions

---

## Phase 8: Testing Strategy

### 1. Unit Tests
- Schedule validation logic
- Distance calculation
- Conflict detection
- Date/time utilities

### 2. Integration Tests
- API endpoints
- Database operations
- Exotel webhook handling
- Notification sending

### 3. End-to-End Tests
- Complete appointment booking flow
- Schedule creation and validation
- Admin operations

### 4. Manual Testing Checklist
- [ ] Doctor registration (admin)
- [ ] Doctor login
- [ ] Schedule creation (valid)
- [ ] Schedule creation (invalid - should show errors)
- [ ] Incoming call handling
- [ ] Location input and geocoding
- [ ] Clinic suggestion accuracy
- [ ] Appointment creation
- [ ] SMS/WhatsApp notification sending
- [ ] Admin dashboard functionality

---

## Phase 9: Deployment

### 1. Backend Deployment
**Options**:
- Railway.app
- Render.com
- DigitalOcean App Platform
- AWS EC2/ECS

**Environment Variables**:
```
DATABASE_URL=your-supabase-connection-string
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_URL=your-supabase-url
EXOTEL_SID=your-exotel-sid
EXOTEL_API_KEY=your-exotel-api-key
EXOTEL_API_TOKEN=your-exotel-api-token
EXOTEL_SENDER_ID=your-exotel-sender-id
GOOGLE_MAPS_API_KEY=your-google-maps-api-key
JWT_SECRET=your-jwt-secret
```

### 2. Frontend Deployment
**Options**:
- Vercel
- Netlify
- Cloudflare Pages

**Environment Variables**:
```
REACT_APP_API_URL=https://your-backend-url.com
REACT_APP_GOOGLE_MAPS_API_KEY=your-google-maps-api-key
```

### 3. Exotel Configuration
- Configure incoming call webhook URL
- Set up SMS sender ID
- Enable WhatsApp business account
- Test webhook connectivity

---

## Phase 10: Post-Launch

### 1. Monitoring
- API error tracking (Sentry)
- Uptime monitoring
- Database performance
- Exotel API usage

### 2. Analytics
- Appointment booking metrics
- Clinic utilization
- Average distance traveled by patients
- Notification delivery rates

### 3. Maintenance
- Regular database backups
- Security updates
- API key rotation
- Performance optimization

---

## Implementation Timeline

### Week 1-2: Foundation
- Set up project structure (frontend + backend)
- Configure Supabase database
- Create database schema
- Set up authentication system

### Week 3-4: Core Features
- Implement doctor/admin management
- Implement clinic management
- Implement schedule management with validation
- Build admin dashboard

### Week 5-6: Appointment System
- Implement location services
- Build appointment booking interface
- Integrate Google Places Autocomplete
- Implement clinic suggestion algorithm

### Week 7-8: Exotel Integration
- Set up Exotel webhooks
- Implement SMS/WhatsApp notifications
- Test incoming call handling
- Build notification logs

### Week 9: Testing & Polish
- Comprehensive testing
- Bug fixes
- UI/UX improvements
- Performance optimization

### Week 10: Deployment
- Deploy backend
- Deploy frontend
- Configure Exotel webhooks
- Production testing

---

## Key Considerations

### 1. Scalability
- Design for multiple hospitals (future)
- Support for more doctors
- Handle high call volumes

### 2. Reliability
- Fallback mechanisms if Exotel is down
- Retry logic for failed notifications
- Database connection pooling

### 3. User Experience
- Fast clinic suggestions (<2 seconds)
- Clear error messages
- Intuitive UI for receptionists
- Mobile-responsive design

### 4. Compliance
- Patient data privacy
- HIPAA considerations (if applicable)
- Data retention policies
- Audit trails

---

## Dependencies & APIs

### Backend (Python)
```
fastapi
uvicorn
supabase-py
pydantic
python-jose[cryptography]
passlib[bcrypt]
python-multipart
requests
geopy
python-dotenv
```

### Frontend (React)
```
react
react-dom
react-router-dom
axios
@react-google-maps/api
date-fns
react-toastify
formik
yup
```

### External APIs
- Supabase (Database)
- Exotel (Telephony, SMS, WhatsApp)
- Google Places API (Autocomplete)
- Google Maps API (Directions)

---

## Success Metrics

1. **Appointment Booking Time**: < 2 minutes from call to confirmation
2. **Clinic Suggestion Accuracy**: > 95% acceptance rate
3. **Notification Delivery**: > 98% success rate
4. **Schedule Conflict Prevention**: 100% (no overlapping appointments)
5. **System Uptime**: > 99.5%

---

## Next Steps After Approval

1. Set up Supabase project and create database schema
2. Initialize backend FastAPI project
3. Initialize frontend React project
4. Create `.env.example` files with required variables
5. Begin Phase 1 implementation (Database + Auth)

---

**This plan is comprehensive and ready for implementation. Please review and approve to proceed.**

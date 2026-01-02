# OptiCare AI - API Quick Reference

## Base URL
```
http://localhost:8000
```

## Authentication

All protected endpoints require Bearer token in header:
```
Authorization: Bearer <your-jwt-token>
```

---

## 🔐 Authentication Endpoints

### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "dr.kazi@opticare.com",
  "password": "OptiCare@2026"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User
```http
GET /api/auth/me
Authorization: Bearer <token>

Response:
{
  "id": "uuid",
  "email": "dr.kazi@opticare.com",
  "full_name": "Dr. Kazi",
  "phone": "+919876543210",
  "role": "admin",
  "is_admin": true,
  "created_at": "2026-01-03T00:00:00Z",
  "updated_at": "2026-01-03T00:00:00Z"
}
```

---

## 👨‍⚕️ Doctor Management (Admin Only)

### List All Doctors
```http
GET /api/doctors
Authorization: Bearer <admin-token>
```

### Create Doctor
```http
POST /api/doctors
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "email": "dr.new@opticare.com",
  "password": "SecurePassword123",
  "full_name": "Dr. New Doctor",
  "phone": "+919876543212",
  "role": "doctor",
  "is_admin": false
}
```

---

## 🏥 Clinic Management

### List All Clinics
```http
GET /api/clinics
Authorization: Bearer <token>
```

### Create Clinic (Admin Only)
```http
POST /api/clinics
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "name": "New Clinic",
  "address": "123 Main St, Mumbai",
  "latitude": 19.0760,
  "longitude": 72.8777,
  "clinic_type": "temporary",
  "doctor_id": "doctor-uuid-here"
}
```

---

## 📅 Schedule Management

### Validate Schedule (Check for Conflicts)
```http
POST /api/schedules/validate
Authorization: Bearer <token>
Content-Type: application/json

{
  "doctor_id": "doctor-uuid",
  "clinic_id": "clinic-uuid",
  "day_of_week": "monday",
  "start_time": "09:00:00",
  "end_time": "17:00:00",
  "start_date": "2026-01-01",
  "end_date": "2026-01-31"
}

Response (No Conflicts):
{
  "is_valid": true,
  "conflicts": [],
  "error_message": null
}

Response (With Conflicts):
{
  "is_valid": false,
  "conflicts": [
    {
      "schedule_id": "uuid",
      "day_of_week": "monday",
      "start_time": "10:00:00",
      "end_time": "18:00:00",
      "clinic_name": "Yari Road Clinic"
    }
  ],
  "error_message": "Schedule conflicts detected. Please adjust the time or date."
}
```

### Create Schedule
```http
POST /api/schedules
Authorization: Bearer <token>
Content-Type: application/json

{
  "doctor_id": "doctor-uuid",
  "clinic_id": "clinic-uuid",
  "day_of_week": "monday",
  "start_time": "09:00:00",
  "end_time": "17:00:00",
  "start_date": "2026-01-01",
  "end_date": "2026-01-31"
}
```

### Get Doctor Schedules
```http
GET /api/schedules/doctor/{doctor_id}
Authorization: Bearer <token>
```

---

## 📋 Appointment Management

### Get Nearest Clinic Suggestions
```http
POST /api/appointments/suggest-clinic
Authorization: Bearer <token>
Content-Type: application/json

{
  "patient_latitude": 19.1317,
  "patient_longitude": 72.8186,
  "doctor_id": "doctor-uuid",
  "requested_date": "2026-01-15",
  "requested_time": "10:00:00"
}

Response:
{
  "suggestions": [
    {
      "clinic_id": "uuid",
      "clinic_name": "Yari Road Clinic",
      "clinic_address": "Yari Road, Versova...",
      "latitude": 19.1317,
      "longitude": 72.8186,
      "distance_km": 0.5,
      "travel_time_mins": 1,
      "schedule_id": "schedule-uuid",
      "available_time_slots": ["09:00:00"]
    }
  ],
  "patient_location": {
    "latitude": 19.1317,
    "longitude": 72.8186
  }
}
```

### Create Appointment (Sends SMS Automatically)
```http
POST /api/appointments
Authorization: Bearer <token>
Content-Type: application/json

{
  "patient_phone": "+919876543210",
  "patient_name": "John Doe",
  "patient_location": "Andheri West, Mumbai",
  "patient_latitude": 19.1136,
  "patient_longitude": 72.8697,
  "doctor_id": "doctor-uuid",
  "clinic_id": "clinic-uuid",
  "appointment_date": "2026-01-15",
  "appointment_time": "10:00:00",
  "schedule_id": "schedule-uuid",
  "exotel_call_sid": "call-sid-from-webhook"
}

Response:
{
  "id": "appointment-uuid",
  "patient_phone": "+919876543210",
  "patient_name": "John Doe",
  "distance_km": 2.5,
  "status": "scheduled",
  "notification_sent": true,
  "google_maps_link": "https://www.google.com/maps/dir/?api=1&destination=19.1136,72.8697",
  ...
}
```

### List Appointments
```http
GET /api/appointments?doctor_id=uuid&status_filter=scheduled
Authorization: Bearer <token>
```

### Update Appointment
```http
PUT /api/appointments/{appointment_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "patient_name": "Updated Name",
  "status": "confirmed"
}
```

### Cancel Appointment
```http
DELETE /api/appointments/{appointment_id}
Authorization: Bearer <token>
```

---

## 📞 Exotel Webhooks

### Incoming Call Webhook
```http
POST /api/exotel/incoming-call
Content-Type: application/json

{
  "CallSid": "unique-call-id",
  "From": "+919876543210",
  "CallStatus": "in-progress"
}

Response:
{
  "success": true,
  "message": "Call logged successfully",
  "call_sid": "unique-call-id",
  "caller_phone": "+919876543210"
}
```

### Test SMS (Development Only)
```http
GET /api/exotel/test-sms?phone=+919876543210&message=Test
```

### Test WhatsApp (Development Only)
```http
GET /api/exotel/test-whatsapp?phone=+919876543210&message=Test
```

---

## 📊 Common Response Codes

- `200 OK` - Success
- `201 Created` - Resource created
- `204 No Content` - Success (no response body)
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Schedule conflict
- `500 Internal Server Error` - Server error

---

## 🎯 Typical Workflow

### 1. Admin Creates Doctor
```
POST /api/auth/login (as admin)
→ POST /api/doctors (create new doctor)
```

### 2. Doctor Sets Schedule
```
POST /api/auth/login (as doctor)
→ POST /api/schedules/validate (check conflicts)
→ POST /api/schedules (create schedule)
```

### 3. Receptionist Books Appointment
```
POST /api/auth/login (as receptionist/admin)
→ POST /api/appointments/suggest-clinic (get suggestions)
→ POST /api/appointments (book appointment - SMS sent automatically)
```

### 4. Incoming Call Flow
```
Exotel → POST /api/exotel/incoming-call (webhook)
→ Receptionist inputs patient location
→ POST /api/appointments/suggest-clinic
→ POST /api/appointments (SMS/WhatsApp sent)
```

---

## 🔧 Development Tips

1. **Always validate schedules** before creating them
2. **Use suggest-clinic** endpoint to get nearest options
3. **Appointments automatically send SMS** when created
4. **Google Maps links** are generated automatically
5. **Distance is calculated** using Haversine formula
6. **Travel time** assumes 30 km/h average speed

---

## 📝 Notes

- All dates in format: `YYYY-MM-DD`
- All times in format: `HH:MM:SS` (24-hour)
- Phone numbers should include country code: `+91XXXXXXXXXX`
- Coordinates: latitude (-90 to 90), longitude (-180 to 180)
- Day of week: lowercase (monday, tuesday, etc.)

---

**For full interactive documentation, visit: http://localhost:8000/docs**

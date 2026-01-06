-- OptiCare AI Database Schema
-- Migration 001: Initial Schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create ENUM types
CREATE TYPE user_role AS ENUM ('admin', 'doctor');
CREATE TYPE clinic_type AS ENUM ('own', 'temporary');
CREATE TYPE day_of_week AS ENUM ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday');
CREATE TYPE appointment_status AS ENUM ('scheduled', 'confirmed', 'cancelled', 'completed');
CREATE TYPE message_type AS ENUM ('sms', 'whatsapp', 'voice');
CREATE TYPE notification_status AS ENUM ('sent', 'failed', 'pending');

-- Table 1: users (Doctors & Admins)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    role user_role NOT NULL DEFAULT 'doctor',
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 2: clinics
CREATE TABLE clinics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    clinic_type clinic_type NOT NULL DEFAULT 'temporary',
    doctor_id UUID REFERENCES users(id) ON DELETE SET NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 3: doctor_schedules
CREATE TABLE doctor_schedules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    doctor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    clinic_id UUID NOT NULL REFERENCES clinics(id) ON DELETE CASCADE,
    day_of_week day_of_week NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_time_range CHECK (start_time < end_time),
    CONSTRAINT valid_date_range CHECK (start_date <= end_date)
);

-- Table 4: appointments
CREATE TABLE appointments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_phone VARCHAR(20) NOT NULL,
    patient_name VARCHAR(255),
    patient_location TEXT NOT NULL,
    patient_latitude DECIMAL(10, 8) NOT NULL,
    patient_longitude DECIMAL(11, 8) NOT NULL,
    doctor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    clinic_id UUID NOT NULL REFERENCES clinics(id) ON DELETE CASCADE,
    schedule_id UUID REFERENCES doctor_schedules(id) ON DELETE SET NULL,
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    distance_km DECIMAL(10, 2),
    status appointment_status DEFAULT 'scheduled',
    exotel_call_sid VARCHAR(255),
    notification_sent BOOLEAN DEFAULT FALSE,
    google_maps_link TEXT,
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 5: exotel_call_logs
CREATE TABLE exotel_call_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    call_sid VARCHAR(255) UNIQUE NOT NULL,
    caller_phone VARCHAR(20) NOT NULL,
    call_status VARCHAR(50),
    call_duration INTEGER,
    appointment_id UUID REFERENCES appointments(id) ON DELETE SET NULL,
    webhook_payload JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 6: notification_logs
CREATE TABLE notification_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    appointment_id UUID NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
    phone_number VARCHAR(20) NOT NULL,
    message_type message_type NOT NULL,
    message_content TEXT NOT NULL,
    exotel_response JSONB,
    status notification_status DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_clinics_type ON clinics(clinic_type);
CREATE INDEX idx_clinics_doctor ON clinics(doctor_id);
CREATE INDEX idx_schedules_doctor ON doctor_schedules(doctor_id);
CREATE INDEX idx_schedules_clinic ON doctor_schedules(clinic_id);
CREATE INDEX idx_schedules_date_range ON doctor_schedules(start_date, end_date);
CREATE INDEX idx_appointments_doctor ON appointments(doctor_id);
CREATE INDEX idx_appointments_clinic ON appointments(clinic_id);
CREATE INDEX idx_appointments_date ON appointments(appointment_date);
CREATE INDEX idx_appointments_status ON appointments(status);
CREATE INDEX idx_appointments_phone ON appointments(patient_phone);
CREATE INDEX idx_call_logs_sid ON exotel_call_logs(call_sid);
CREATE INDEX idx_call_logs_phone ON exotel_call_logs(caller_phone);
CREATE INDEX idx_notification_logs_appointment ON notification_logs(appointment_id);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply updated_at triggers to all tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clinics_updated_at BEFORE UPDATE ON clinics
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_schedules_updated_at BEFORE UPDATE ON doctor_schedules
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_appointments_updated_at BEFORE UPDATE ON appointments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert initial admin user (Dr. Kazi)
-- Password: OptiCare@2026 (hashed with bcrypt)
-- You should change this password after first login
INSERT INTO users (email, password_hash, full_name, phone, role, is_admin)
VALUES (
    'dr.kazi@opticare.com',
    '$2b$12$jahBLitUDQpbHxaEEDHFouC/a9Gx/f/LBIHDmvZU4UVG3b2.MKexy', -- OptiCare@2026
    'Dr. Kazi',
    '+919876543210',
    'admin',
    TRUE
);

-- Insert Dr. Deepti
INSERT INTO users (email, password_hash, full_name, phone, role, is_admin)
VALUES (
    'dr.deepti@opticare.com',
    '$2b$12$jahBLitUDQpbHxaEEDHFouC/a9Gx/f/LBIHDmvZU4UVG3b2.MKexy', -- OptiCare@2026
    'Dr. Deepti',
    '+919876543211',
    'doctor',
    FALSE
);

-- Insert Dr. Kazi's own clinics
INSERT INTO clinics (name, address, latitude, longitude, clinic_type, doctor_id)
VALUES 
(
    'Yari Road Clinic',
    'Yari Road, Versova, Andheri West, Mumbai, Maharashtra 400061',
    19.1317,
    72.8186,
    'own',
    (SELECT id FROM users WHERE email = 'dr.kazi@opticare.com')
),
(
    'Andheri Clinic',
    'Andheri West, Mumbai, Maharashtra 400053',
    19.1136,
    72.8697,
    'own',
    (SELECT id FROM users WHERE email = 'dr.kazi@opticare.com')
);

-- Add comments for documentation
COMMENT ON TABLE users IS 'Stores doctor and admin user information';
COMMENT ON TABLE clinics IS 'Stores clinic information including own and temporary clinics';
COMMENT ON TABLE doctor_schedules IS 'Stores doctor availability schedules';
COMMENT ON TABLE appointments IS 'Stores patient appointment information';
COMMENT ON TABLE exotel_call_logs IS 'Logs all incoming calls from Exotel';
COMMENT ON TABLE notification_logs IS 'Logs all SMS/WhatsApp notifications sent';

import React, { useState } from 'react';
import Navbar from '../components/common/Navbar';
import { motion, AnimatePresence } from 'framer-motion';
import { FaSearch, FaMapMarkerAlt, FaCalendarAlt, FaUser, FaPhoneAlt, FaHospital, FaClock, FaRoute } from 'react-icons/fa';
import { appointmentAPI } from '../services/api';
import { toast } from 'react-toastify';
import { format } from 'date-fns';

const AppointmentsPage = () => {
    const [step, setStep] = useState(1); // 1: Search, 2: Select, 3: Confirm
    const [loading, setLoading] = useState(false);
    const [suggestions, setSuggestions] = useState([]);
    const [formData, setFormData] = useState({
        patient_phone: '',
        patient_name: '',
        location: '',
        latitude: 19.1136, // Default to Mumbai
        longitude: 72.8697,
        doctor_id: '', // Would select from dropdown
        date: format(new Date(), 'yyyy-MM-dd'),
        time: '10:00',
    });
    const [selectedClinic, setSelectedClinic] = useState(null);

    // Mock Doctors for demo
    const doctors = [
        { id: '1', name: 'Dr. Kazi' },
        { id: '2', name: 'Dr. Deepti' }
    ];

    const handleSearch = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            // In real app, geocode address here. For demo, we use default lat/lng
            // or if you have geocoding service.

            const response = await appointmentAPI.suggestClinic({
                patient_latitude: formData.latitude,
                patient_longitude: formData.longitude,
                doctor_id: formData.doctor_id || doctors[0].id, // Default to first doctor
                requested_date: formData.date,
                requested_time: formData.time + ':00'
            });

            setSuggestions(response.suggestions);
            setStep(2);
        } catch (error) {
            toast.error('No clinics found for this criteria');
            // Mock suggestions for demo purpose if backend fails (e.g. valid date check)
            // setSuggestions(mockSuggestions); 
        } finally {
            setLoading(false);
        }
    };

    const handleBook = async () => {
        if (!selectedClinic) return;
        setLoading(true);
        try {
            await appointmentAPI.create({
                patient_phone: formData.patient_phone,
                patient_name: formData.patient_name,
                patient_location: formData.location,
                patient_latitude: formData.latitude,
                patient_longitude: formData.longitude,
                doctor_id: formData.doctor_id || doctors[0].id,
                clinic_id: selectedClinic.clinic_id,
                appointment_date: formData.date,
                appointment_time: selectedClinic.available_time_slots[0], // simplified
                schedule_id: selectedClinic.schedule_id
            });
            toast.success('Appointment booked & SMS sent!');
            setStep(1);
            setFormData({ ...formData, patient_phone: '', patient_name: '', location: '' });
            setSuggestions([]);
        } catch (error) {
            toast.error('Booking failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="col-bg">
            <Navbar />
            <div className="container" style={{ marginTop: '2rem' }}>
                <h1 style={{ marginBottom: '1.5rem' }}>Book Appointment</h1>

                <div className="grid-2">
                    {/* Booking Form */}
                    <motion.div
                        className="card"
                        initial={{ x: -20, opacity: 0 }}
                        animate={{ x: 0, opacity: 1 }}
                    >
                        <h3 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <div style={{ background: 'var(--primary)', color: 'white', borderRadius: '50%', width: '24px', height: '24px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem' }}>1</div>
                            Patient Details
                        </h3>

                        <form onSubmit={handleSearch}>
                            <div style={{ marginBottom: '1rem' }}>
                                <label>Phone Number</label>
                                <div style={{ position: 'relative' }}>
                                    <FaPhoneAlt style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                                    <input
                                        type="tel"
                                        placeholder="+91 98765 43210"
                                        value={formData.patient_phone}
                                        onChange={e => setFormData({ ...formData, patient_phone: e.target.value })}
                                        style={{ paddingLeft: '2.5rem' }}
                                        required
                                    />
                                </div>
                            </div>

                            <div style={{ marginBottom: '1rem' }}>
                                <label>Patient Name (Optional)</label>
                                <div style={{ position: 'relative' }}>
                                    <FaUser style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                                    <input
                                        type="text"
                                        placeholder="John Doe"
                                        value={formData.patient_name}
                                        onChange={e => setFormData({ ...formData, patient_name: e.target.value })}
                                        style={{ paddingLeft: '2.5rem' }}
                                    />
                                </div>
                            </div>

                            <div style={{ marginBottom: '1rem' }}>
                                <label>Location</label>
                                <div style={{ position: 'relative' }}>
                                    <FaMapMarkerAlt style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                                    <input
                                        type="text"
                                        placeholder="e.g. Andheri West"
                                        value={formData.location}
                                        onChange={e => setFormData({ ...formData, location: e.target.value })}
                                        style={{ paddingLeft: '2.5rem' }}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="grid-2">
                                <div>
                                    <label>Doctor</label>
                                    <select
                                        value={formData.doctor_id}
                                        onChange={e => setFormData({ ...formData, doctor_id: e.target.value })}
                                    >
                                        {doctors.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
                                    </select>
                                </div>
                                <div>
                                    <label>Date</label>
                                    <input
                                        type="date"
                                        value={formData.date}
                                        onChange={e => setFormData({ ...formData, date: e.target.value })}
                                        required
                                    />
                                </div>
                            </div>

                            <button className="btn btn-primary" style={{ width: '100%', marginTop: '1.5rem' }} disabled={loading}>
                                {loading ? 'Analyzing...' : 'Find Nearest Clinic'}
                            </button>
                        </form>
                    </motion.div>

                    {/* Results Area */}
                    <div style={{ position: 'relative' }}>
                        {suggestions.length > 0 && (
                            <motion.div
                                initial={{ x: 20, opacity: 0 }}
                                animate={{ x: 0, opacity: 1 }}
                            >
                                <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <div style={{ background: 'var(--secondary)', color: 'white', borderRadius: '50%', width: '24px', height: '24px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem' }}>2</div>
                                    Suggested Clinics
                                </h3>

                                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                                    {suggestions.map((clinic, idx) => (
                                        <div
                                            key={idx}
                                            className="card"
                                            style={{
                                                border: selectedClinic === clinic ? '2px solid var(--primary)' : '2px solid transparent',
                                                cursor: 'pointer',
                                                padding: '1rem'
                                            }}
                                            onClick={() => setSelectedClinic(clinic)}
                                        >
                                            <div className="flex-between">
                                                <h4 style={{ color: 'var(--primary-dark)' }}>{clinic.clinic_name}</h4>
                                                <div className="badge" style={{ background: '#dcfce7', color: '#166534', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.8rem', fontWeight: '600' }}>
                                                    {clinic.distance_km} km
                                                </div>
                                            </div>
                                            <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                                                <FaMapMarkerAlt size={12} /> {clinic.clinic_address}
                                            </p>
                                            <div className="flex-between" style={{ marginTop: '0.5rem' }}>
                                                <span style={{ fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                                                    <FaRoute /> ~{clinic.travel_time_mins} mins
                                                </span>
                                                <span style={{ fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                                                    <FaClock /> {clinic.available_time_slots[0]}
                                                </span>
                                            </div>
                                        </div>
                                    ))}
                                </div>

                                {selectedClinic && (
                                    <motion.div
                                        initial={{ y: 20, opacity: 0 }}
                                        animate={{ y: 0, opacity: 1 }}
                                        style={{ marginTop: '1.5rem' }}
                                    >
                                        <button className="btn btn-primary" style={{ width: '100%', padding: '1rem' }} onClick={handleBook} disabled={loading}>
                                            {loading ? 'Booking...' : 'Confirm Appointment'}
                                        </button>
                                        <p style={{ textAlign: 'center', marginTop: '0.5rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                                            This will automatically send an SMS to {formData.patient_phone}
                                        </p>
                                    </motion.div>
                                )}
                            </motion.div>
                        )}

                        {suggestions.length === 0 && !loading && (
                            <div className="flex-center" style={{ height: '100%', color: 'var(--text-muted)', flexDirection: 'column', opacity: 0.5 }}>
                                <FaSearch size={48} style={{ marginBottom: '1rem' }} />
                                <p>Enter details to find nearest clinics</p>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AppointmentsPage;

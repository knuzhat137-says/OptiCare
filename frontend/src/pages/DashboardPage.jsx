import React from 'react';
import Navbar from '../components/common/Navbar';
import { useAuth } from '../context/AuthContext';
import { FaCalendarPlus, FaUserMd, FaClinicMedical, FaClock } from 'react-icons/fa';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';

const StatCard = ({ title, value, icon: Icon, color, delay }) => (
    <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: delay * 0.1 }}
        className="card flex-between"
        style={{ borderLeft: `4px solid ${color}` }}
    >
        <div>
            <h3 style={{ fontSize: '2rem', marginBottom: '0.25rem', color: color }}>{value}</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{title}</p>
        </div>
        <div style={{
            background: `${color}20`,
            padding: '1rem',
            borderRadius: '50%',
            color: color
        }}>
            <Icon size={24} />
        </div>
    </motion.div>
);

const ActionButton = ({ title, desc, icon: Icon, to, color }) => (
    <Link to={to} style={{ textDecoration: 'none' }}>
        <motion.div
            whileHover={{ scale: 1.02 }}
            className="card"
            style={{ height: '100%', cursor: 'pointer', borderTop: `4px solid ${color}` }}
        >
            <div style={{ marginBottom: '1rem', color: color }}>
                <Icon size={32} />
            </div>
            <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>{title}</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{desc}</p>
        </motion.div>
    </Link>
);

const DashboardPage = () => {
    const { user, isAdmin } = useAuth();

    // Mock data for now
    const stats = [
        { title: 'Appointments Today', value: '12', icon: FaClock, color: '#0ea5e9' },
        { title: 'Active Doctors', value: '2', icon: FaUserMd, color: '#8b5cf6' },
        { title: 'Clinics Open', value: '2', icon: FaClinicMedical, color: '#10b981' },
    ];

    return (
        <div className="col-bg">
            <Navbar />
            <div className="container" style={{ marginTop: '2rem', paddingBottom: '3rem' }}>
                <div style={{ marginBottom: '2rem' }}>
                    <h1 className="animate-fade-in">Good Morning, {user?.full_name?.split(' ')[0]}</h1>
                    <p className="animate-fade-in" style={{ color: 'var(--text-muted)' }}>Here's what's happening at OptiCare today.</p>
                </div>

                <div className="grid-3" style={{ marginBottom: '2rem' }}>
                    {stats.map((stat, i) => (
                        <StatCard key={i} {...stat} delay={i} />
                    ))}
                </div>

                <h2 style={{ marginBottom: '1.5rem', fontSize: '1.5rem' }}>Quick Actions</h2>
                <div className="grid-3">
                    <ActionButton
                        title="Book Appointment"
                        desc="Schedule a new patient appointment using AI assistance."
                        icon={FaCalendarPlus}
                        to="/appointments"
                        color="var(--primary)"
                    />
                    {isAdmin && (
                        <ActionButton
                            title="Manage Doctors"
                            desc="Add or update doctor profiles and permissions."
                            icon={FaUserMd}
                            to="/doctors"
                            color="var(--secondary)"
                        />
                    )}
                    <ActionButton
                        title="Update Schedule"
                        desc="Modify availability and clinic timings."
                        icon={FaClock}
                        to="/schedules"
                        color="#f59e0b"
                    />
                </div>
            </div>
        </div>
    );
};

export default DashboardPage;

import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { Link, useLocation } from 'react-router-dom';
import { FaSignOutAlt, FaCalendarAlt, FaUserMd, FaHospital, FaClinicMedical } from 'react-icons/fa';

const Navbar = () => {
    const { user, logout, isAdmin } = useAuth();
    const location = useLocation();

    const isActive = (path) => location.pathname === path;

    const NavItem = ({ to, icon: Icon, children }) => (
        <Link
            to={to}
            style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                padding: '0.5rem 1rem',
                borderRadius: 'var(--radius-md)',
                color: isActive(to) ? 'var(--primary)' : 'var(--text-muted)',
                background: isActive(to) ? 'rgba(15, 118, 110, 0.1)' : 'transparent',
                fontWeight: isActive(to) ? '600' : '500',
                transition: 'all 0.2s',
            }}
        >
            <Icon size={18} />
            <span>{children}</span>
        </Link>
    );

    return (
        <nav className="glass-panel" style={{
            margin: '0',
            borderRadius: '0',
            borderBottom: '1px solid rgba(0,0,0,0.05)',
            padding: '0.75rem 0',
            position: 'sticky',
            top: 0,
            zIndex: 100
        }}>
            <div className="container flex-between">
                <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <div style={{
                        background: 'var(--primary)',
                        color: 'white',
                        padding: '0.4rem',
                        borderRadius: 'var(--radius-md)',
                        display: 'flex'
                    }}>
                        <FaHospital size={20} />
                    </div>
                    <span style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--primary-dark)' }}>
                        OptiCare AI
                    </span>
                </Link>

                <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <NavItem to="/dashboard" icon={FaCalendarAlt}>Dashboard</NavItem>
                    <NavItem to="/appointments" icon={FaClinicMedical}>Appointments</NavItem>
                    {isAdmin && (
                        <>
                            <NavItem to="/doctors" icon={FaUserMd}>Doctors</NavItem>
                            <NavItem to="/clinics" icon={FaHospital}>Clinics</NavItem>
                        </>
                    )}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                    <div style={{ textAlign: 'right', lineHeight: '1.2' }}>
                        <div style={{ fontWeight: '600' }}>{user?.full_name}</div>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'capitalize' }}>
                            {user?.role}
                        </div>
                    </div>

                    <button
                        onClick={logout}
                        className="btn btn-secondary"
                        style={{ padding: '0.5rem', borderRadius: '50%', width: '36px', height: '36px' }}
                        title="Log Out"
                    >
                        <FaSignOutAlt />
                    </button>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;

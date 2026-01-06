from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import auth, doctors, clinics, schedules, appointments, exotel_webhooks

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Smart appointment scheduling assistant for OptiCare Eye Hospital",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"] + settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(doctors.router, prefix="/api/doctors", tags=["Doctors"])
app.include_router(clinics.router, prefix="/api/clinics", tags=["Clinics"])
app.include_router(schedules.router, prefix="/api/schedules", tags=["Schedules"])
app.include_router(appointments.router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(exotel_webhooks.router, prefix="/api/exotel", tags=["Exotel"])


@app.get("/")
async def root():
    return {
        "message": "Welcome to OptiCare AI API",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

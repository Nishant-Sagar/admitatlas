import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict

router = APIRouter()
# Set DATABASE_PATH to a file on a persistent volume in production.
database = Path(os.getenv("DATABASE_PATH") or Path(__file__).with_name("leads.sqlite3"))


class Lead(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    phone: str = Field(pattern=r"^\+?[0-9]{7,15}$")
    track: Literal["India", "Abroad"]
    level: Literal["Undergraduate", "Postgraduate", "Doctorate", "Undecided"]
    interest: str = Field(max_length=100)
    consent: Literal["yes"]


@router.post("/api/leads", status_code=201)
def capture(lead: Lead):
    try:
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
                name TEXT, email TEXT, phone TEXT, track TEXT, level TEXT,
                interest TEXT, consent TEXT)""")
            db.execute("""INSERT INTO leads(name,email,phone,track,level,interest,consent)
                VALUES (:name,:email,:phone,:track,:level,:interest,:consent)""",
                lead.model_dump())
    except sqlite3.Error:
        raise HTTPException(503, "Unable to save request")
    return {"saved": True}


class ApplicationRequest(Lead):
    track: Literal["Abroad"]
    interest: Literal["United States", "United Kingdom", "Canada", "Australia", "Ireland", "New Zealand", "Germany", "Dubai"]
    course: str = Field(min_length=2, max_length=120)
    institution: str = Field(max_length=120)
    intake: str = Field(max_length=50)


@router.post("/api/application-requests", status_code=201)
def request_assistance(request: ApplicationRequest):
    try:
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS application_requests (
                id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
                name TEXT, email TEXT, phone TEXT, destination TEXT, level TEXT,
                course TEXT, institution TEXT, intake TEXT, preparation_consent TEXT)""")
            db.execute("""INSERT INTO application_requests
                (name,email,phone,destination,level,course,institution,intake,preparation_consent)
                VALUES (:name,:email,:phone,:interest,:level,:course,:institution,:intake,:consent)""",
                request.model_dump())
    except sqlite3.Error:
        raise HTTPException(503, "Unable to save request")
    return {"saved": True}


services = json.loads((Path(__file__).resolve().parents[1] / "frontend/services/catalog.json").read_text())


class ServiceRequest(Lead):
    service: str = Field(min_length=1, max_length=80)


@router.post("/api/service-requests", status_code=201)
def request_quote(request: ServiceRequest):
    if request.service not in services:
        raise HTTPException(422, "Unknown service")
    try:
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS service_requests (
                id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
                name TEXT, email TEXT, phone TEXT, track TEXT, level TEXT,
                service TEXT, interest TEXT, consent TEXT)""")
            db.execute("""INSERT INTO service_requests
                (name,email,phone,track,level,service,interest,consent)
                VALUES (:name,:email,:phone,:track,:level,:service,:interest,:consent)""",
                request.model_dump())
    except sqlite3.Error:
        raise HTTPException(503, "Unable to save request")
    return {"saved": True}


class Contact(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    topic: Literal["Admissions", "Application help", "Services", "Cancellation or refund", "Privacy request", "Feedback"]
    message: str = Field(min_length=10, max_length=1500)
    consent: Literal["yes"]


@router.post("/api/contact", status_code=201)
def contact(request: Contact):
    try:
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS contact_requests (
                id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
                name TEXT, email TEXT, topic TEXT, message TEXT, consent TEXT)""")
            db.execute("""INSERT INTO contact_requests(name,email,topic,message,consent)
                VALUES (:name,:email,:topic,:message,:consent)""", request.model_dump())
    except sqlite3.Error:
        raise HTTPException(503, "Unable to save message")
    return {"saved": True}

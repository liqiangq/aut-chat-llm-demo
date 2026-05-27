import json
import os
import re
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "enrolments.sqlite"

FACULTY_PROGRAMMES = {
    "Business, Economics and Law": [
        "Accounting",
        "Business Analytics",
        "Economics",
        "Finance",
        "Marketing",
    ],
    "Culture and Society": [
        "Education",
        "International Studies",
        "Languages",
        "Psychology",
        "Social Sciences",
    ],
    "Design and Creative Technologies": [
        "Communication Design",
        "Computer Science",
        "Creative Technologies",
        "Digital Design",
        "Software Engineering",
    ],
    "Health and Environmental Sciences": [
        "Biomedical Science",
        "Environmental Science",
        "Health Science",
        "Nursing",
        "Sport and Recreation",
    ],
}

SAMPLE_QUESTIONS = [
    "Show enrolments by faculty.",
    "Show domestic and international enrolments by year.",
    "Which programmes had the most students?",
    "Show Computer Science enrolments by year.",
    "How many international students were in the Economics programme by year for the last 5 years?",
]

FORBIDDEN_SQL = re.compile(
    r";|--|/\*|\*/|\b(insert|update|delete|drop|alter|create|replace|truncate|attach|detach|pragma|vacuum)\b",
    re.IGNORECASE,
)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    question: str
    sql: str
    columns: list[str]
    rows: list[dict[str, Any]]
    chart: dict[str, Any]
    note: str | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    yield


app = FastAPI(title="AUT Chat LLM Demo", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def seed_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS enrolment_summary (
                year INTEGER NOT NULL,
                faculty TEXT NOT NULL,
                programme TEXT NOT NULL,
                student_type TEXT NOT NULL CHECK (student_type IN ('Domestic', 'International')),
                enrolled INTEGER NOT NULL CHECK (enrolled >= 0)
            )
            """
        )

        existing_rows = connection.execute(
            "SELECT COUNT(*) AS total_rows FROM enrolment_summary"
        ).fetchone()["total_rows"]

        if existing_rows:
            return

        rows = []
        for year in range(2018, 2024):
            year_offset = year - 2018
            for faculty_index, (faculty, programmes) in enumerate(FACULTY_PROGRAMMES.items()):
                for programme_index, programme in enumerate(programmes):
                    base = 95 + faculty_index * 18 + programme_index * 11
                    growth = year_offset * (7 + programme_index)
                    domestic = base + growth
                    international = int(base * 0.34) + year_offset * (4 + faculty_index)

                    if programme == "Computer Science":
                        domestic += 95 + year_offset * 18
                        international += 45 + year_offset * 10
                    elif programme == "Economics":
                        domestic += 35 + year_offset * 5
                        international += 30 + year_offset * 8
                    elif programme == "Nursing":
                        domestic += 85 + year_offset * 14
                    elif programme == "Software Engineering":
                        domestic += 70 + year_offset * 16
                        international += 30 + year_offset * 7

                    rows.append((year, faculty, programme, "Domestic", domestic))
                    rows.append((year, faculty, programme, "International", international))

        connection.executemany(
            """
            INSERT INTO enrolment_summary
                (year, faculty, programme, student_type, enrolled)
            VALUES (?, ?, ?, ?, ?)
            """,
            rows,
        )
        connection.commit()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/metadata")
def metadata() -> dict[str, Any]:
    seed_database()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total_rows,
                MIN(year) AS min_year,
                MAX(year) AS max_year,
                COUNT(DISTINCT faculty) AS faculties,
                COUNT(DISTINCT programme) AS programmes,
                SUM(enrolled) AS total_students
            FROM enrolment_summary
            """
        ).fetchone()

    return {
        "total_rows": row["total_rows"],
        "year_range": f"{row['min_year']}-{row['max_year']}",
        "faculties": row["faculties"],
        "programmes": row["programmes"],
        "total_students": row["total_students"],
        "sample_questions": SAMPLE_QUESTIONS,
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    seed_database()

    generated = generate_query(request.question)
    validate_sql(generated["sql"])

    with get_connection() as connection:
        rows = [dict(row) for row in connection.execute(generated["sql"]).fetchall()]

    columns = list(rows[0].keys()) if rows else infer_columns(generated["sql"])

    return ChatResponse(
        question=request.question,
        sql=generated["sql"],
        columns=columns,
        rows=rows,
        chart=generated["chart"],
        note=generated.get("note"),
    )


def generate_query(question: str) -> dict[str, Any]:
    llm_result = generate_query_with_llm(question)
    if llm_result:
        return llm_result

    normalized = question.strip().lower()
    max_year = latest_year()

    if "domestic" in normalized and "international" in normalized and "year" in normalized:
        return {
            "sql": """
                SELECT year, student_type, SUM(enrolled) AS total_students
                FROM enrolment_summary
                GROUP BY year, student_type
                ORDER BY year, student_type
            """,
            "chart": {
                "type": "line",
                "x": "year",
                "y": "total_students",
                "series": "student_type",
            },
            "note": None,
        }

    if "computer science" in normalized:
        return {
            "sql": """
                SELECT year, SUM(enrolled) AS total_students
                FROM enrolment_summary
                WHERE programme = 'Computer Science'
                GROUP BY year
                ORDER BY year
            """,
            "chart": {"type": "line", "x": "year", "y": "total_students"},
            "note": None,
        }

    if "economics" in normalized and "international" in normalized:
        first_year = max_year - 4
        return {
            "sql": f"""
                SELECT year, SUM(enrolled) AS total_students
                FROM enrolment_summary
                WHERE programme = 'Economics'
                    AND student_type = 'International'
                    AND year >= {first_year}
                GROUP BY year
                ORDER BY year
            """,
            "chart": {"type": "line", "x": "year", "y": "total_students"},
            "note": f"Showing international Economics enrolments from {first_year} to {max_year}.",
        }

    if "programme" in normalized or "program" in normalized or "most students" in normalized:
        return {
            "sql": """
                SELECT programme, SUM(enrolled) AS total_students
                FROM enrolment_summary
                GROUP BY programme
                ORDER BY total_students DESC
                LIMIT 10
            """,
            "chart": {"type": "bar", "x": "programme", "y": "total_students"},
            "note": "Showing the top 10 programmes by total enrolments.",
        }

    if "faculty" in normalized or "faculties" in normalized:
        return {
            "sql": """
                SELECT faculty, SUM(enrolled) AS total_students
                FROM enrolment_summary
                GROUP BY faculty
                ORDER BY total_students DESC
            """,
            "chart": {"type": "bar", "x": "faculty", "y": "total_students"},
            "note": None,
        }

    return {
        "sql": """
            SELECT year, SUM(enrolled) AS total_students
            FROM enrolment_summary
            GROUP BY year
            ORDER BY year
        """,
        "chart": {"type": "line", "x": "year", "y": "total_students"},
        "note": "I did not recognise a specific grouping, so I showed total enrolments by year.",
    }


def generate_query_with_llm(question: str) -> dict[str, Any] | None:
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI
    except ImportError:
        return None

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1"),
    )

    system_prompt = """
You convert questions about the SQLite table enrolment_summary into safe read-only SQL.
The table columns are year, faculty, programme, student_type, enrolled.
Return JSON only with keys: sql, chart, note.
chart must include type, x, y, and optional series. Use only SELECT statements against enrolment_summary.
Limit broad programme rankings to 10 rows.
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "openai/gpt-4.1-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
            temperature=0,
        )
        content = response.choices[0].message.content or ""
        parsed = json.loads(content)
        validate_sql(parsed["sql"])
        return {
            "sql": parsed["sql"],
            "chart": parsed.get("chart") or {"type": "bar", "x": "year", "y": "total_students"},
            "note": parsed.get("note"),
        }
    except Exception:
        return None


def validate_sql(sql: str) -> None:
    compact = " ".join(sql.split()).lower()
    if not compact.startswith("select "):
        raise HTTPException(status_code=400, detail="Only SELECT queries are allowed.")
    if " from enrolment_summary" not in compact:
        raise HTTPException(status_code=400, detail="Queries must use enrolment_summary.")
    if FORBIDDEN_SQL.search(sql):
        raise HTTPException(status_code=400, detail="Unsafe SQL was rejected.")


def infer_columns(sql: str) -> list[str]:
    select_part = " ".join(sql.split()).split(" FROM ", maxsplit=1)[0]
    raw_columns = select_part.replace("SELECT ", "", 1).split(",")
    columns = []

    for column in raw_columns:
        alias_match = re.search(r"\s+AS\s+([A-Za-z_][A-Za-z0-9_]*)", column, re.IGNORECASE)
        if alias_match:
            columns.append(alias_match.group(1))
        else:
            columns.append(column.strip().split(".")[-1])

    return columns


def latest_year() -> int:
    with get_connection() as connection:
        return connection.execute("SELECT MAX(year) AS max_year FROM enrolment_summary").fetchone()[
            "max_year"
        ]

import os
import threading

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    Float,
    String,
    Text,
    select,
    insert,
    update,
    delete,
    event,
)


BASE_DIR = Path(__file__).resolve().parent


def utc_now():
    return datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    )


metadata = MetaData()


checkins = Table(
    "checkins",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("day", String(10), nullable=False),
    Column("created_at", String(40), nullable=False),
    Column("mood", Integer, nullable=False),
    Column("emotion", String(40), nullable=True),
    Column("energy", Integer, nullable=False),
    Column("stress", Integer, nullable=False),
    Column("social", Integer, nullable=False),
    Column("sleep", Float, nullable=False),
    Column("free_time", Integer, nullable=False),
    Column("preference", String(60), nullable=False),
    Column("recommendation", String(60), nullable=False),
    Column("tree_result", String(60), nullable=False),
    Column("forest_result", String(60), nullable=False),
    Column("cluster_result", String(60), nullable=False),
    Column("cluster_id", Integer, nullable=False),
    Column("explanation", Text, nullable=False),
    Column("model_version", String(40), nullable=False),
)


journals = Table(
    "journals",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("day", String(10), nullable=False),
    Column("created_at", String(40), nullable=False),
    Column("title", String(150), nullable=False),
    Column("note", Text, nullable=False),
)


profiles = Table(
    "profiles",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(80), nullable=False),
    Column("flower_name", String(80), nullable=False),
    Column("water", Integer, nullable=False),
    Column("sunlight", Integer, nullable=False),
    Column("food", Integer, nullable=False),
)


class Database:
    def __init__(self, url=None):
        url = url or os.getenv("DATABASE_URL")

        if not url:
            database_file = BASE_DIR / "moodbloom.db"
            url = f"sqlite:///{database_file.as_posix()}"

        if url.startswith("postgres://"):
            url = url.replace(
                "postgres://",
                "postgresql+psycopg://",
                1,
            )

        if url.startswith("postgresql://"):
            url = url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1,
            )

        self.is_sqlite = url.startswith("sqlite")

        options = {
            "pool_pre_ping": True,
        }

        if self.is_sqlite:
            options["connect_args"] = {
                "check_same_thread": False,
                "timeout": 30,
            }

        self.engine = create_engine(url, **options)

        if self.is_sqlite:
            @event.listens_for(self.engine, "connect")
            def sqlite_settings(connection, record):
                cursor = connection.cursor()
                cursor.execute("PRAGMA busy_timeout=30000")
                cursor.close()

        self.lock = threading.RLock()

        metadata.create_all(self.engine)

        # Preserve old records while adding detailed emotions.
        from sqlalchemy import inspect, text

        existing = {
            column["name"]
            for column in inspect(self.engine).get_columns("checkins")
        }

        if "emotion" not in existing:
            with self.engine.begin() as connection:
                connection.execute(
                    text(
                        "ALTER TABLE checkins "
                        "ADD COLUMN emotion VARCHAR(40)"
                    )
                )

        self._ensure_profile()

    def _ensure_profile(self):
        values = {
            "id": 1,
            "name": "Friend",
            "flower_name": "Bloom",
            "water": 0,
            "sunlight": 0,
            "food": 0,
        }

        if self.is_sqlite:
            from sqlalchemy.dialects.sqlite import insert as upsert
        else:
            from sqlalchemy.dialects.postgresql import insert as upsert

        statement = (
            upsert(profiles)
            .values(**values)
            .on_conflict_do_nothing(
                index_elements=[profiles.c.id]
            )
        )

        with self.engine.begin() as connection:
            connection.execute(statement)

    def _rows(self, statement):
        with self.engine.connect() as connection:
            return [
                dict(row)
                for row in connection.execute(
                    statement
                ).mappings().all()
            ]

    def get_profile(self):
        rows = self._rows(
            select(profiles).where(profiles.c.id == 1)
        )

        if not rows:
            self._ensure_profile()
            rows = self._rows(select(profiles))

        return rows[0]

    def update_profile(self, name, flower_name):
        with self.engine.begin() as connection:
            connection.execute(
                update(profiles)
                .where(profiles.c.id == 1)
                .values(
                    name=name.strip()[:80] or "Friend",
                    flower_name=flower_name.strip()[:80] or "Bloom",
                )
            )

    def care_for_flower(self, action):
        allowed = ["water", "sunlight", "food"]

        if action not in allowed:
            raise ValueError("Unknown flower action.")

        column = profiles.c[action]

        with self.engine.begin() as connection:
            connection.execute(
                update(profiles)
                .where(profiles.c.id == 1)
                .values({action: column + 1})
            )

    def list_checkins(self):
        return self._rows(
            select(checkins).order_by(
                checkins.c.day.desc(),
                checkins.c.id.desc(),
            )
        )

    def save_checkin(self, values, prediction, record_id=None):
        fields = [
            "day",
            "mood",
            "energy",
            "stress",
            "social",
            "sleep",
            "free_time",
            "preference",
        ]

        model_fields = [
            "recommendation",
            "tree_result",
            "forest_result",
            "cluster_result",
            "cluster_id",
            "explanation",
            "model_version",
        ]

        data = {
            key: values[key]
            for key in fields
        }

        if "emotion" in values:
            data["emotion"] = values["emotion"]

        elif record_id is not None:
            # The old editing form only has a five-level scale.
            # Remove an obsolete detailed emotion if its score changes.
            with self.engine.connect() as connection:
                previous = connection.execute(
                    select(checkins.c.mood).where(
                        checkins.c.id == int(record_id)
                    )
                ).scalar_one_or_none()

            if previous != values["mood"]:
                data["emotion"] = None

        data.update({
            key: prediction[key]
            for key in model_fields
        })

        with self.engine.begin() as connection:
            if record_id is None:
                data["created_at"] = utc_now()

                result = connection.execute(
                    insert(checkins).values(**data)
                )

                return result.inserted_primary_key[0]

            result = connection.execute(
                update(checkins)
                .where(checkins.c.id == int(record_id))
                .values(**data)
            )

            if result.rowcount == 0:
                raise ValueError("Check-in no longer exists.")

            return record_id

    def delete_checkin(self, record_id):
        with self.engine.begin() as connection:
            connection.execute(
                delete(checkins).where(
                    checkins.c.id == int(record_id)
                )
            )

    def list_journals(self):
        return self._rows(
            select(journals).order_by(
                journals.c.day.desc(),
                journals.c.id.desc(),
            )
        )

    def save_journal(self, day, title, note, record_id=None):
        data = {
            "day": str(day),
            "title": title.strip()[:150] or "A little reflection",
            "note": note.strip(),
        }

        if not data["note"]:
            raise ValueError("Please write something first.")

        with self.engine.begin() as connection:
            if record_id is None:
                data["created_at"] = utc_now()

                connection.execute(
                    insert(journals).values(**data)
                )
            else:
                result = connection.execute(
                    update(journals)
                    .where(journals.c.id == int(record_id))
                    .values(**data)
                )

                if result.rowcount == 0:
                    raise ValueError("Journal entry no longer exists.")

    def delete_journal(self, record_id):
        with self.engine.begin() as connection:
            connection.execute(
                delete(journals).where(
                    journals.c.id == int(record_id)
                )
            )

    def export_all(self):
        return {
            "exported_at": utc_now(),
            "profile": self.get_profile(),
            "checkins": self.list_checkins(),
            "journals": self.list_journals(),
        }

    def clear_all(self):
        with self.lock:
            with self.engine.begin() as connection:
                connection.execute(delete(checkins))
                connection.execute(delete(journals))

                connection.execute(
                    update(profiles)
                    .where(profiles.c.id == 1)
                    .values(
                        name="Friend",
                        flower_name="Bloom",
                        water=0,
                        sunlight=0,
                        food=0,
                    )
                )
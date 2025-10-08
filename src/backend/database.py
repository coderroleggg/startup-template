import asyncio
import psycopg2
import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import HTTPException, status
from models import Job, JobCreate, JobStatus, Credit, CreditCreate, CreditUpdate, CreditType

class Database:
    def __init__(self):
        self.connection = None
        
    async def connect(self):
        await asyncio.sleep(0.1)  # Simulate async connection
        database_url = os.getenv("DATABASE_URL", "postgresql://thumbnail_user:thumbnail_password@localhost:5432/thumbnail_editor")
        self.connection = psycopg2.connect(database_url)
        await self.run_migrations()
    
    async def disconnect(self):
        if self.connection:
            self.connection.close()
    
    async def run_migrations(self):
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        # Create migrations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS migrations (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Check if initial migration already ran
        cursor.execute("SELECT COUNT(*) FROM migrations WHERE name = 'initial_schema'")
        if cursor.fetchone()[0] == 0:
            # Run jobs table migration
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id VARCHAR(36) PRIMARY KEY,
                    type VARCHAR(100) NOT NULL,
                    status VARCHAR(50) NOT NULL,
                    input_data JSONB NOT NULL,
                    result_data JSONB,
                    error_message TEXT,
                    queue_position INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP
                )
            """)
            
            cursor.execute("""
                INSERT INTO migrations (name) VALUES ('add_jobs_table')
            """)
        
        # Check if users table migration already ran
        cursor.execute("SELECT COUNT(*) FROM migrations WHERE name = 'add_users_table'")
        if cursor.fetchone()[0] == 0:
            # Run users table migration
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    name VARCHAR(255),
                    profile_picture TEXT,
                    google_id VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_tokens (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    access_token TEXT NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    refresh_token TEXT,
                    refresh_token_expires_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_google_id ON users(google_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_tokens_user_id ON user_tokens(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_tokens_access_token ON user_tokens(access_token)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_tokens_refresh_token ON user_tokens(refresh_token)")
            
            cursor.execute("""
                INSERT INTO migrations (name) VALUES ('add_users_table')
            """)
            
        # Check if credits table migration already ran
        cursor.execute("SELECT COUNT(*) FROM migrations WHERE name = 'add_credits_table'")
        if cursor.fetchone()[0] == 0:
            # Add credits table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS credits (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    amount INTEGER NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    description VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_credits_user_id ON credits(user_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_credits_type ON credits(type)")
            
            cursor.execute("""
                INSERT INTO migrations (name) VALUES ('add_credits_table')
            """)
            
        # Check if jobs user_id migration already ran
        cursor.execute("SELECT COUNT(*) FROM migrations WHERE name = 'add_user_id_to_jobs'")
        if cursor.fetchone()[0] == 0:
            # Add user_id column to jobs table
            cursor.execute("""
                ALTER TABLE jobs ADD COLUMN user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
            """)
            
            # Create index for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_jobs_user_id ON jobs(user_id)")
            
            cursor.execute("""
                INSERT INTO migrations (name) VALUES ('add_user_id_to_jobs')
            """)

        self.connection.commit()
        cursor.close()

    async def create_job(self, job_id: str, job: JobCreate) -> Job:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        now = datetime.utcnow()
        
        cursor.execute("""
            INSERT INTO jobs (id, type, status, user_id, input_data, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id, type, status, user_id, input_data, result_data, error_message, queue_position, created_at, updated_at, completed_at
        """, (job_id, job.type, JobStatus.QUEUED.value, job.user_id, json.dumps(job.input_data), now, now))
        
        row = cursor.fetchone()
        self.connection.commit()
        cursor.close()
        
        return Job(
            id=row[0],
            type=row[1],
            status=JobStatus(row[2]),
            user_id=row[3],
            input_data=row[4],
            result_data=row[5],
            error_message=row[6],
            queue_position=row[7],
            created_at=row[8],
            updated_at=row[9],
            completed_at=row[10]
        )
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, type, status, user_id, input_data, result_data, error_message, queue_position, created_at, updated_at, completed_at
            FROM jobs WHERE id = %s
        """, (job_id,))
        
        row = cursor.fetchone()
        cursor.close()
        
        if not row:
            return None
        
        return Job(
            id=row[0],
            type=row[1],
            status=JobStatus(row[2]),
            user_id=row[3],
            input_data=row[4],
            result_data=row[5],
            error_message=row[6],
            queue_position=row[7],
            created_at=row[8],
            updated_at=row[9],
            completed_at=row[10]
        )
    
    async def update_job_status(self, job_id: str, status: JobStatus, result_data: Optional[Dict[str, Any]] = None, error_message: Optional[str] = None, queue_position: Optional[int] = None) -> Optional[Job]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        updates = ["status = %s", "updated_at = %s"]
        values = [status.value, datetime.utcnow()]
        
        if result_data is not None:
            updates.append("result_data = %s")
            values.append(json.dumps(result_data))
            
        if error_message is not None:
            updates.append("error_message = %s")
            values.append(error_message)
            
        if queue_position is not None:
            updates.append("queue_position = %s")
            values.append(queue_position)
            
        if status in [JobStatus.COMPLETED, JobStatus.FAILED]:
            updates.append("completed_at = %s")
            values.append(datetime.utcnow())
            
        values.append(job_id)
        
        cursor.execute(f"""
            UPDATE jobs SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, type, status, user_id, input_data, result_data, error_message, queue_position, created_at, updated_at, completed_at
        """, values)
        
        row = cursor.fetchone()
        self.connection.commit()
        cursor.close()
        
        if not row:
            return None
        
        return Job(
            id=row[0],
            type=row[1],
            status=JobStatus(row[2]),
            user_id=row[3],
            input_data=row[4],
            result_data=row[5],
            error_message=row[6],
            queue_position=row[7],
            created_at=row[8],
            updated_at=row[9],
            completed_at=row[10]
        )

    async def get_user_jobs(self, user_id: int) -> List[Job]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, type, status, user_id, input_data, result_data, error_message, queue_position, created_at, updated_at, completed_at
            FROM jobs WHERE user_id = %s ORDER BY created_at DESC
        """, (user_id,))
        
        jobs = []
        for row in cursor.fetchall():
            jobs.append(Job(
                id=row[0],
                type=row[1],
                status=JobStatus(row[2]),
                user_id=row[3],
                input_data=row[4],
                result_data=row[5],
                error_message=row[6],
                queue_position=row[7],
                created_at=row[8],
                updated_at=row[9],
                completed_at=row[10]
            ))
        
        cursor.close()
        return jobs

    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, email, name, profile_picture, google_id, created_at, updated_at
            FROM users WHERE email = %s
        """, (email,))
        
        row = cursor.fetchone()
        cursor.close()
        
        if not row:
            return None
            
        return {
            "id": row[0],
            "email": row[1],
            "name": row[2],
            "profile_picture": row[3],
            "google_id": row[4],
            "created_at": row[5],
            "updated_at": row[6]
        }

    async def create_user(self, email: str, name: str, profile_picture: Optional[str] = None, google_id: Optional[str] = None) -> Dict[str, Any]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        try:
            now = datetime.utcnow()
            cursor.execute("""
                INSERT INTO users (email, name, profile_picture, google_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (email) DO UPDATE SET
                    name = EXCLUDED.name,
                    profile_picture = EXCLUDED.profile_picture,
                    google_id = EXCLUDED.google_id,
                    updated_at = EXCLUDED.updated_at
                RETURNING id, email, name, profile_picture, google_id, created_at, updated_at
            """, (email, name, profile_picture, google_id, now, now))
            
            row = cursor.fetchone()
            user_id = row[0]
            
            # Check if user already has credits (for existing users)
            cursor.execute("SELECT COUNT(*) FROM credits WHERE user_id = %s", (user_id,))
            has_credits = cursor.fetchone()[0] > 0
            
            # Grant initial 10 credits only to new users
            if not has_credits:
                cursor.execute("""
                    INSERT INTO credits (user_id, amount, type, description, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, 10, CreditType.REGULAR.value, "Initial user credits", now, now))
            
            self.connection.commit()
            cursor.close()
            
            return {
                "id": row[0],
                "email": row[1],
                "name": row[2],
                "profile_picture": row[3],
                "google_id": row[4],
                "created_at": row[5],
                "updated_at": row[6]
            }
        except Exception as e:
            self.connection.rollback()
            cursor.close()
            raise e

    async def update_user(self, user_id: int, name: Optional[str] = None, profile_picture: Optional[str] = None, google_id: Optional[str] = None) -> Dict[str, Any]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        updates = ["updated_at = %s"]
        values = [datetime.utcnow()]
        
        if name is not None:
            updates.append("name = %s")
            values.append(name)
            
        if profile_picture is not None:
            updates.append("profile_picture = %s")
            values.append(profile_picture)
            
        if google_id is not None:
            updates.append("google_id = %s")
            values.append(google_id)
            
        values.append(user_id)
        
        cursor.execute(f"""
            UPDATE users SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, email, name, profile_picture, google_id, created_at, updated_at
        """, values)
        
        row = cursor.fetchone()
        self.connection.commit()
        cursor.close()
        
        return {
            "id": row[0],
            "email": row[1],
            "name": row[2],
            "profile_picture": row[3],
            "google_id": row[4],
            "created_at": row[5],
            "updated_at": row[6]
        }

    async def save_user_token(self, user_id: int, access_token: str, expires_at: datetime, refresh_token: str, refresh_token_expires_at: datetime):
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        now = datetime.utcnow()
        cursor.execute("""
            INSERT INTO user_tokens (user_id, access_token, expires_at, refresh_token, refresh_token_expires_at, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (user_id, access_token, expires_at, refresh_token, refresh_token_expires_at, now, now))
        
        self.connection.commit()
        cursor.close()

    async def get_user_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, user_id, access_token, expires_at, refresh_token, refresh_token_expires_at, created_at, updated_at
            FROM user_tokens WHERE refresh_token = %s AND refresh_token_expires_at > %s
        """, (refresh_token, datetime.utcnow()))
        
        row = cursor.fetchone()
        cursor.close()
        
        if not row:
            return None
            
        return {
            "id": row[0],
            "user_id": row[1],
            "access_token": row[2],
            "expires_at": row[3],
            "refresh_token": row[4],
            "refresh_token_expires_at": row[5],
            "created_at": row[6],
            "updated_at": row[7]
        }

    async def update_user_token(self, old_refresh_token: str, new_access_token: str, expires_at: datetime, new_refresh_token: str, refresh_token_expires_at: datetime):
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        now = datetime.utcnow()
        cursor.execute("""
            UPDATE user_tokens 
            SET access_token = %s, expires_at = %s, refresh_token = %s, refresh_token_expires_at = %s, updated_at = %s
            WHERE refresh_token = %s AND refresh_token_expires_at > %s
        """, (new_access_token, expires_at, new_refresh_token, refresh_token_expires_at, now, old_refresh_token, now))
        
        # Check if the update actually affected a row (prevents race conditions)
        if cursor.rowcount == 0:
            cursor.close()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token not found or expired"
            )
        
        self.connection.commit()
        cursor.close()

    async def delete_user_token(self, user_id: int, access_token: str):
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM user_tokens WHERE user_id = %s AND access_token = %s", (user_id, access_token))
        self.connection.commit()
        cursor.close()

    async def create_credit(self, credit: CreditCreate) -> Credit:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        now = datetime.utcnow()
        cursor.execute("""
            INSERT INTO credits (user_id, amount, type, description, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, user_id, amount, type, description, created_at, updated_at
        """, (credit.user_id, credit.amount, credit.type.value, credit.description, now, now))
        
        row = cursor.fetchone()
        self.connection.commit()
        cursor.close()
        
        return Credit(
            id=row[0],
            user_id=row[1],
            amount=row[2],
            type=CreditType(row[3]),
            description=row[4],
            created_at=row[5],
            updated_at=row[6]
        )

    async def get_user_credits(self, user_id: int) -> List[Credit]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, user_id, amount, type, description, created_at, updated_at
            FROM credits WHERE user_id = %s ORDER BY created_at DESC
        """, (user_id,))
        
        credits = []
        for row in cursor.fetchall():
            credits.append(Credit(
                id=row[0],
                user_id=row[1],
                amount=row[2],
                type=CreditType(row[3]),
                description=row[4],
                created_at=row[5],
                updated_at=row[6]
            ))
        
        cursor.close()
        return credits

    async def get_user_total_credits(self, user_id: int) -> int:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) as total_credits
            FROM credits WHERE user_id = %s
        """, (user_id,))
        
        row = cursor.fetchone()
        cursor.close()
        
        return row[0] if row else 0

    async def get_user_credits_by_type(self, user_id: int, credit_type: CreditType) -> List[Credit]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, user_id, amount, type, description, created_at, updated_at
            FROM credits WHERE user_id = %s AND type = %s ORDER BY created_at DESC
        """, (user_id, credit_type.value))
        
        credits = []
        for row in cursor.fetchall():
            credits.append(Credit(
                id=row[0],
                user_id=row[1],
                amount=row[2],
                type=CreditType(row[3]),
                description=row[4],
                created_at=row[5],
                updated_at=row[6]
            ))
        
        cursor.close()
        return credits

    async def update_credit(self, credit_id: int, credit_update: CreditUpdate) -> Optional[Credit]:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        
        updates = ["updated_at = %s"]
        values = [datetime.utcnow()]
        
        if credit_update.amount is not None:
            updates.append("amount = %s")
            values.append(credit_update.amount)
            
        if credit_update.type is not None:
            updates.append("type = %s")
            values.append(credit_update.type.value)
            
        if credit_update.description is not None:
            updates.append("description = %s")
            values.append(credit_update.description)
            
        values.append(credit_id)
        
        cursor.execute(f"""
            UPDATE credits SET {', '.join(updates)}
            WHERE id = %s
            RETURNING id, user_id, amount, type, description, created_at, updated_at
        """, values)
        
        row = cursor.fetchone()
        self.connection.commit()
        cursor.close()
        
        if not row:
            return None
        
        return Credit(
            id=row[0],
            user_id=row[1],
            amount=row[2],
            type=CreditType(row[3]),
            description=row[4],
            created_at=row[5],
            updated_at=row[6]
        )

    async def delete_credit(self, credit_id: int) -> bool:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM credits WHERE id = %s", (credit_id,))
        deleted = cursor.rowcount > 0
        self.connection.commit()
        cursor.close()
        return deleted

    async def count_user_non_failed_jobs(self, user_id: int) -> int:
        await asyncio.sleep(0.1)
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT COUNT(*) as non_failed_jobs_count
            FROM jobs WHERE user_id = %s AND status != %s
        """, (user_id, JobStatus.FAILED.value))
        
        row = cursor.fetchone()
        cursor.close()
        
        return row[0] if row else 0


# Global database instance
db = Database()
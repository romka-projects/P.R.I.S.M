from core.repositories.base import BaseRepository


class SettingsRepository(BaseRepository):
    def get(self, key, default=""):
        self.cursor.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
        row = self.cursor.fetchone()
        return row[0] if row else default

    def set(self, key, value):
        self.cursor.execute(
            """
            INSERT OR REPLACE INTO app_settings (key, value)
            VALUES (?, ?)
            """,
            (key, value),
        )
        self.conn.commit()

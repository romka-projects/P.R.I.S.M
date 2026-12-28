class BaseRepository:
    def __init__(self, connection):
        self.conn = connection
        self.cursor = connection.cursor()

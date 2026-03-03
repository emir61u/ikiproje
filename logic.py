import sqlite3

class FootballManager:
    """
    Database ile iletişim kurar ve oyuncu önerileri döndürür.
    """

    def __init__(self, database):
        self.database = database

    def __connect(self):
        """Database bağlantısı açar."""
        return sqlite3.connect(self.database)

    def recommend_players(self, budget_million, request_text, limit=5):
        """
        Bütçeye uygun oyuncuları döndürür. 
        Şu an sadece bütçe ve overall_rating sıralaması var.
        request_text ileride pozisyon/yaş filtresi için kullanılabilir.
        """
        conn = self.__connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        sql = """
        SELECT
            player_name,
            position,
            overall_rating,
            age,
            market_value_million_eur,
            club
        FROM players
        WHERE market_value_million_eur <= ?
        ORDER BY overall_rating DESC
        LIMIT ?
        """

        cursor.execute(sql, (budget_million, limit))
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]
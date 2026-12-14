from database.DB_connect import DBConnect
from model.artist import Artist

class DAO:

    @staticmethod
    def get_all_artists():

        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT *
                FROM artist a
                """
        cursor.execute(query)
        for row in cursor:
            artist = Artist(id=row['id'], name=row['name'])
            result.append(artist)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_artists_with_min_albums(min_albums, artists_dictionary):
        conn = DBConnect.get_connection()
        result = []
        if conn is None:
            return result
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT al.artist_id
                FROM album al
                GROUP BY al.artist_id
                HAVING COUNT(*) >= %s
                """
        cursor.execute(query, (min_albums,))
        for row in cursor:
            artist = artists_dictionary[row['artists_id']]
            result.append(artist)
        cursor.close()
        conn.close()
        return result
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
            artist = artists_dictionary[row['artist_id']]
            result.append(artist)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_edges(min_albums):
        """
        Archi (id1, id2, peso) tra gli artisti con almeno min_albums album.
        peso = numero di generi in comune.
        """
        conn = DBConnect.get_connection()
        result = []
        if conn is None:
            return result
        cursor = conn.cursor(dictionary=True)
        query = """
                WITH valid AS (SELECT artist_id
                               FROM album
                               GROUP BY artist_id
                               HAVING COUNT(*) >= %s),
                     ag AS (SELECT DISTINCT al.artist_id, t.genre_id
                            FROM album al
                                     JOIN track t ON t.album_id = al.id
                            WHERE al.artist_id IN (SELECT artist_id FROM valid)
                              AND t.genre_id IS NOT NULL)
                SELECT a1.artist_id AS id1,
                       a2.artist_id AS id2,
                       COUNT(*)     AS peso
                FROM ag a1
                         JOIN ag a2
                              ON a1.genre_id = a2.genre_id
                                  AND a1.artist_id < a2.artist_id
                GROUP BY a1.artist_id, a2.artist_id 
                """
        cursor.execute(query, (min_albums,))
        for row in cursor:
            result.append((row['id1'], row['id2'], row['peso']))
        cursor.close()
        conn.close()
        return result


    @staticmethod
    def get_artists_with_long_track(min_ms):
        """Insieme degli id degli artisti con almeno una canzone di durata >= min_ms."""
        conn = DBConnect.get_connection()
        result = set()
        if conn is None:
            return result
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT DISTINCT al.artist_id
                FROM album al
                         JOIN track t ON t.album_id = al.id
                WHERE t.milliseconds >= %s
                """
        cursor.execute(query, (min_ms,))
        for row in cursor:
            result.add(row['artist_id'])
        cursor.close()
        conn.close()
        return result
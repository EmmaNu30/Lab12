from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_magazzini():
        cnx = DBConnect.get_connection()
        result = {}
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ SELECT * FROM magazzino """
        try:
            cursor.execute(query)
            for row in cursor:
                m = Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=float(row["superficie"]),
                    capienza=int(row["capienza"]),
                    attivo=bool(row["attivo"])
                )
                result[m.id] = m
        except Exception as e:
            print(f"Errore durante la query get_magazzini: {e}")
            result = None
        finally:
            try:
                cursor.fetchall()
            except Exception:
                pass
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_rotte_fino_anno(year: int):
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """
                SELECT *
                FROM rotta
                WHERE anno <= %s
                """
        try:
            cursor.execute(query, (year,))
            for row in cursor:
                r = Rotta(
                    id=row["id"],
                    id_magazzino1=row["id_magazzino1"],
                    id_magazzino2=row["id_magazzino2"],
                    distanza=float(row["distanza"]),
                    tipo_strada=row["tipo_strada"],
                    durata=row["durata"],
                    anno=int(row["anno"])
                )
                result.append(r)
        except Exception as e:
            print(f"Errore durante la query get_rottee_fino_anno: {e}")
            result = None
        finally:
            try:
                cursor.fetchall()
            except Exception:
                pass
            cursor.close()
            cnx.close()

        return result
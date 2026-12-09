import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()
        self._fattori_strada = {
            "autostrada": 1,
            "statale": 1.5,
            "sterrata": 2
        }

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G = nx.Graph()

        magazzini = DAO.get_magazzini()
        if not magazzini:
            return

        rotte = DAO.get_rotte_fino_anno(year)
        if not rotte:
            return

        for rotta in rotte:
            m1 = magazzini.get(rotta.id_magazzino1)
            m2 = magazzini.get(rotta.id_magazzino2)
            fattore = self._fattori_strada.get(rotta.tipo_strada)

            if m1 is not None and m2 is not None and m1 != m2 and fattore is not None:
                peso = float(rotta.distanza) * fattore
                if self.G.has_edge(m1, m2):
                    if peso < self.G[m1][m2]["weight"]:
                        self.G[m1][m2]["weight"] = peso
                        self.G[m1][m2]["rotta"] = rotta
                else:
                    self.G.add_edge(m1, m2, weight=peso, rotta=rotta)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = []
        for _, _, dati in self.G.edges(data=True):
            pesi.append(dati["weight"])
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0
        for _, _, dati in self.G.edges(data=True):
            peso = dati["weight"]
            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def _cammino_minimo_networkx(self, start, end, soglia):
        sub_g = nx.Graph()
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] > soglia:
                sub_g.add_edge(u, v, weight=dati["weight"])

        if start not in sub_g or end not in sub_g:
            return []

        miglior_cammino = []
        miglior_peso = float("inf")

        for cammino in nx.all_simple_paths(sub_g, source=start, target=end):
            if len(cammino) >= 3:
                peso_totale = sum(sub_g[cammino[i]][cammino[i + 1]]["weight"] for i in range(len(cammino) - 1))
                if peso_totale < miglior_peso:
                    miglior_peso = peso_totale
                    miglior_cammino = cammino

        return miglior_cammino

    def _cammino_minimo_ricorsivo(self, start, end, soglia):
        if start not in self.G or end not in self.G or start == end:
            return []

        stato = {
            "miglior_cammino": [],
            "miglior_peso": float("inf")
        }

        def _dfs(corrente, visitati, percorso, peso_attuale):
            if peso_attuale >= stato["miglior_peso"]:
                return

            if corrente == end:
                if len(percorso) >= 3 and peso_attuale < stato["miglior_peso"]:
                    stato["miglior_peso"] = peso_attuale
                    stato["miglior_cammino"] = list(percorso)
                return

            for vicino in self.G.neighbors(corrente):
                peso_arco = self.G[corrente][vicino]["weight"]
                if vicino not in visitati and peso_arco > soglia:
                    visitati.add(vicino)
                    percorso.append(vicino)
                    _dfs(vicino, visitati, percorso, peso_attuale + peso_arco)
                    percorso.pop()
                    visitati.remove(vicino)

        _dfs(start, {start}, [start], 0.0)
        return stato["miglior_cammino"]

    def get_cammino_minimo(self, start, end, soglia):
        cammino_nx = self._cammino_minimo_networkx(start, end, soglia)
        cammino_ric = self._cammino_minimo_ricorsivo(start, end, soglia)

        peso_nx = self._calcola_peso_cammino(cammino_nx)
        peso_ric = self._calcola_peso_cammino(cammino_ric)

        if cammino_nx and cammino_ric:
            assert abs(peso_nx - peso_ric) < 1e-9

        return cammino_ric if cammino_ric else cammino_nx

    def _calcola_peso_cammino(self, cammino):
        if not cammino or len(cammino) < 2:
            return float("inf")
        totale = 0.0
        for i in range(len(cammino) - 1):
            if not self.G.has_edge(cammino[i], cammino[i + 1]):
                return float("inf")
            totale += self.G[cammino[i]][cammino[i + 1]]["weight"]
        return totale

    def get_edge_weight(self, u, v):
        if self.G.has_edge(u, v):
            return self.G[u][v]["weight"]
        return None
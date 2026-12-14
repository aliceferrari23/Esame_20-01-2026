import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._artists_list = []
        self._artists_dictionary = {}
        self._min_albums = 0
        self._nodes = []
        self._selected_artists = None
        self._best_path = []
        self._best_weight = -1
        self.load_all_artists()

    def load_all_artists(self):
        self._artists_list = DAO.get_all_artists()
        for a in self._artists_list:
            self._artists_dictionary[a.id] = a

    def load_artists_with_min_albums(self, min_albums):
        self._min_albums = min_albums
        self._artists_list = DAO.get_artists_with_min_albums(min_albums, self._artists_dictionary)

    def build_graph(self):
        self._graph.clear()
        self._graph = nx.Graph()
        self._graph.add_nodes_from(self._artists_list)
        for id1, id2, peso in DAO.get_edges(self._min_albums):
            self._graph.add_edge(self._artists_dictionary[id1],
                                 self._artists_dictionary[id2],
                                 weight=peso)
        return self._graph


    def get_num_nodes(self):
        return self._graph.number_of_nodes()

    def get_num_edges(self):
        return self._graph.number_of_edges()

    def get_artists(self):
        return self._artists_list

    def get_artist_by_id(self, id_artist):
        return self._artists_dictionary.get(id_artist)

    def is_in_graph(self, artist):
        return artist in self._graph

    def get_connected_artists(self, artist):
        """Lista di (vicino, peso) ordinata per peso crescente."""
        if artist not in self._graph:
            return []
        result = []
        for n in self._graph.neighbors(artist):
            peso = self._graph[artist][n]["weight"]
            result.append((n, peso))
        result.sort(key=lambda x: (x[1], x[0].id))
        return result

    def get_best_path(self, start, n_art, d_min):
        """
        Cammino di peso massimo con n_art nodi, che parte da start e
        passa solo per artisti con almeno una canzone lunga >= d_min minuti.
        Restituisce (cammino, peso); cammino vuoto se non esiste.
        """
        valid_ids = DAO.get_artists_with_long_track(d_min * 60000)
        self._valid_nodes = set()
        for a in self._graph.nodes:
            if a.id in valid_ids:
                self._valid_nodes.add(a)
        self._best_path = []
        self._best_weight = -1
        if start in self._valid_nodes:
            self._ricorsione([start], 0, n_art)
        return self._best_path, self._best_weight

    def _ricorsione(self, path, weight, n_art):
        # caso terminale: cammino completo
        if len(path) == n_art:
            if weight > self._best_weight:
                self._best_weight = weight
                self._best_path = list(path)
            return
        # caso ricorsivo: provo ogni vicino valido non ancora visitato
        last = path[-1]
        for n in self._graph.neighbors(last):
            if n in self._valid_nodes and n not in path:
                path.append(n)
                self._ricorsione(path, weight + self._graph[last][n]["weight"], n_art)
                path.pop()
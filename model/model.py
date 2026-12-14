import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._artists_list = []
        self._artists_dictionary = {}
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
        pass

    def build_graph(self):
        pass


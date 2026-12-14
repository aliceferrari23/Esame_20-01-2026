import flet as ft
from UI.view import View
from model.model import Model

class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_create_graph(self, e):
        self._view.txt_result.controls.clear()
        # validazione input
        text = self._view.txtNumAlbumMin.value
        try:
            n_alb = int(text)
        except (ValueError, TypeError):
            self._view.show_alert("Inserire un numero intero valido per il numero minimo di album.")
            return
        if n_alb <= 0:
            self._view.show_alert("Il numero minimo di album deve essere maggiore di 0.")
            return

        # costruzione grafo
        try:
            self._model.load_artists_with_min_albums(n_alb)
            self._model.build_graph()
        except Exception as ex:
            self._view.show_alert(f"Errore durante la creazione del grafo: {ex}")
            return
        self._view.txt_result.controls.append(
            ft.Text(f"Grafo creato: {self._model.get_num_nodes()} nodi (artisti), "
                    f"{self._model.get_num_edges()} archi"))
        # popolo il dropdown e abilito i controlli
        self._view.ddArtist.options.clear()
        for a in self._model.get_artists():
            self._view.ddArtist.options.append(ft.dropdown.Option(key=str(a.id), text=a.name))
        self._view.ddArtist.value = None

        abilita = self._model.get_num_nodes() > 0
        self._view.ddArtist.disabled = not abilita
        self._view.btnArtistsConnected.disabled = not abilita
        self._view.txtMinDuration.disabled = not abilita
        self._view.txtMaxArtists.disabled = not abilita
        self._view.btnSearchArtists.disabled = not abilita
        self._view.update_page()

    def handle_connected_artists(self, e):
        pass



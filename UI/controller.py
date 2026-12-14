import math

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


        self._view.ddArtist.disabled = False
        self._view.btnArtistsConnected.disabled = False
        self._view.txtMinDuration.disabled = False
        self._view.txtMaxArtists.disabled = False
        self._view.btnSearchArtists.disabled = False
        self._view.update_page()

    def handle_connected_artists(self, e):
        self._view.txt_result.controls.clear()
        key = self._view.ddArtist.value
        if key is None:
            self._view.show_alert("Selezionare un artista dalla casella a discesa.")
            self._view.update_page()
            return
        artist = self._model.get_artist_by_id(int(key))
        if artist is None or not self._model.is_in_graph(artist):
            self._view.show_alert("Artista non presente nel grafo.")
            self._view.update_page()
            return
        connessi = self._model.get_connected_artists(artist)
        self._view.txt_result.controls.append(
            ft.Text(f"Artisti direttamente collegati all'artista {artist}"))
        for vicino, peso in connessi:
            self._view.txt_result.controls.append(
                ft.Text(f"{vicino} - Numero di generi in comune: {peso}"))
        self._view.update_page()

    def handle_search_path(self, e):
        self._view.txt_result.controls.clear()

        # artista di partenza
        key = self._view.ddArtist.value
        if key is None:
            self._view.show_alert("Selezionare un artista dalla casella a discesa.")
            self._view.update_page()
            return
        start = self._model.get_artist_by_id(int(key))
        if start is None or not self._model.is_in_graph(start):
            self._view.show_alert("Artista non presente nel grafo.")
            self._view.update_page()
            return

        # d_min: numero frazionario > 0 (accetto anche la virgola)
        try:
            d_min = float(self._view.txtMinDuration.value.replace(",", "."))
        except (ValueError, TypeError, AttributeError):
            self._view.show_alert("Inserire un numero valido per la durata minima (minuti).")
            self._view.update_page()
            return
        if d_min <= 0:
            self._view.show_alert("La durata minima deve essere un numero maggiore di 0.")
            self._view.update_page()
            return

        # n_art: intero tra 1 e il numero di artisti nel menu
        max_art = self._model.get_num_nodes()
        try:
            n_art = int(self._view.txtMaxArtists.value)
        except (ValueError, TypeError):
            self._view.show_alert("Inserire un numero intero valido per il numero massimo di artisti.")
            self._view.update_page()
            return
        if n_art < 1 or n_art > max_art:
            self._view.show_alert(f"Il numero di artisti deve essere compreso tra 1 e {max_art}.")
            self._view.update_page()
            return

        # ricerca del cammino
        try:
            path, weight = self._model.get_best_path(start, n_art, d_min)
        except Exception as ex:
            self._view.show_alert(f"Errore durante la ricerca del cammino: {ex}")
            self._view.update_page()
            return

        if not path:
            self._view.txt_result.controls.append(
                ft.Text(f"Nessun cammino di lunghezza {n_art} dall'artista {start} "
                        f"con artisti che hanno una canzone di almeno {d_min} minuti"))
        else:
            self._view.txt_result.controls.append(
                ft.Text(f"Cammino di peso massimo dall'artista {start}"))
            self._view.txt_result.controls.append(ft.Text(f"Lunghezza {len(path)}"))
            for a in path:
                self._view.txt_result.controls.append(ft.Text(f"{a}"))
            self._view.txt_result.controls.append(ft.Text(f"Peso massimo {weight}"))
        self._view.update_page()



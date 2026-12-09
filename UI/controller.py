import flet as ft
from UI.view import View
from model.model import Model


class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_grafo(self, e):
        """Callback per il pulsante 'Crea Grafo'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            anno = int(self._view.txt_anno.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per l'anno.")
            return
        if anno < 1950 or anno > 2024:
            self._view.show_alert("Anno fuori intervallo (1950-2024).")
            return

        self._model.build_weighted_graph(anno)
        self._view.lista_visualizzazione_1.controls.clear()
        self._view.lista_visualizzazione_1.controls.append(
            ft.Text(f"Grafo calcolato: {self._model.G.number_of_nodes()} nodi, {self._model.G.number_of_edges()} archi")
        )
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.lista_visualizzazione_1.controls.append(ft.Text("Nessuna rotta fino all'anno indicato."))
        else:
            self._view.lista_visualizzazione_1.controls.append(ft.Text(f"Peso min: {min_p:.2f}, Peso max: {max_p:.2f}"))
        self._popola_dropdown_magazzini()
        self._view.page.update()

    def handle_conta_archi(self, e):
        """Callback per il pulsante 'Conta Archi'."""
        if getattr(self._model, "G", None) is None:
            return

        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.show_alert("Crea prima il grafo.")
            return
        if soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f})")
            return

        minori, maggiori = self._model.count_edges_by_threshold(soglia)
        self._view.lista_visualizzazione_2.controls.clear()
        self._view.lista_visualizzazione_2.controls.append(ft.Text(f"Archi < {soglia}: {minori}, Archi > {soglia}: {maggiori}"))
        self._view.page.update()

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def _popola_dropdown_magazzini(self):
        nodi = list(self._model.G.nodes())
        nuove_opzioni=[]

        for m in nodi:
            etichetta=f"{m.nome} ({m.citta})"
            try:
                opt = ft.DropdownOption(key=str(m.id), text=etichetta)
            except AttributeError:
                opt = ft.dropdown.Option(key=str(m.id), text=etichetta)
            nuove_opzioni.append(opt)

        self._view.dd_partenza.options=list(nuove_opzioni)
        self._view.dd_arrivo.options=list(nuove_opzioni)
        self._view.dd_partenza.value = None
        self._view.dd_arrivo.value = None
        self._view.page.update()

        for m in nodi:
            etichetta = f"{m.nome} ({m.citta})"
            self._view.dd_partenza.options.append(ft.dropdown.Option(key=str(m.id), text=etichetta))
            self._view.dd_arrivo.options.append(ft.dropdown.Option(key=str(m.id), text=etichetta))

        self._view.dd_partenza.update()
        self._view.dd_arrivo.update()

    def _trova_magazzino_da_key(self, key_str):
        if not key_str:
            return None
        try:
            id_m = int(key_str)
        except ValueError:
            return None
        return next((m for m in self._model.G.nodes() if m.id == id_m), None)

    def handle_cammino_minimo(self, e):
        """Callback per il pulsante 'Cammino Minimo'."""
        if getattr(self._model, "G", None) is None or self._model.G.number_of_edges() == 0:
            self._view.show_alert("Crea prima un grafo con almeno una rotta.")
            return

        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un valore numerico valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None or soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f}).")
            return

        if not self._view.dd_partenza.options or not self._view.dd_arrivo.options:
            self._popola_dropdown_magazzini()

        partenza = self._trova_magazzino_da_key(self._view.dd_partenza.value)
        arrivo = self._trova_magazzino_da_key(self._view.dd_arrivo.value)

        if partenza is None or arrivo is None:
            self._view.show_alert("Seleziona sia il magazzino di partenza sia quello di arrivo.")
            return

        if partenza == arrivo:
            self._view.show_alert("Partenza e arrivo devono essere due magazzini diversi.")
            return

        cammino = self._model.get_cammino_minimo(partenza, arrivo, soglia)
        self._view.lista_visualizzazione_3.controls.clear()

        if not cammino:
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text("Nessun cammino valido trovato con i vincoli richiesti (almeno 2 archi e peso > soglia).")
            )
        else:
            peso_totale = 0.0
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text(f"Cammino minimo da {partenza.nome} a {arrivo.nome} ({len(cammino) - 1} archi):")
            )
            for i in range(len(cammino) - 1):
                u = cammino[i]
                v = cammino[i + 1]
                peso = self._model.get_edge_weight(u, v)
                peso_totale += peso
                self._view.lista_visualizzazione_3.controls.append(
                    ft.Text(f"{u.nome} --> {v.nome} | peso: {peso:.2f}")
                )
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text(f"Peso totale del cammino: {peso_totale:.2f}")
            )

        self._view.page.update()


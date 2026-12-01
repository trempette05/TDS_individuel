import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from accueil import Accueil



# PAGE POUR RECHERCHER LES TOURNOIS EXISTANTS
class Page_Rechercher_Tournoi(ctk.CTkFrame):

    # Initialiser la page de recherche
    def __init__(self, master=None, controlleur=None):
        super().__init__(master, fg_color="white")

        self.controlleur = controlleur
        self.show_page()

    # Afficher la liste des tournois
    def show_page(self):
        ctk.CTkLabel(
            self,
            text="Tournois existants",
            font=("Arial", 22, "bold"),
            text_color="black"
        ).pack(pady=15)

        # Champ pour rechercher un tournoi
        self.recherche = ctk.CTkEntry(
            self,
            width=360,
            placeholder_text="Nom ou catégorie"
        )
        self.recherche.pack(pady=7)

        # Actualiser les resultats pendant la saisie
        self.recherche.bind(
            "<KeyRelease>",
            lambda event: self.actualiser()
        )

        self.zone = ctk.CTkScrollableFrame(
            self,
            width=550,
            height=245
        )
        self.zone.pack(pady=7)

        ctk.CTkButton(
            self,
            text="Accueil",
            command=lambda: self.controlleur.changer_page(Accueil)
        ).pack(pady=5)

        self.actualiser()

    # Mettre a jour la liste des tournois trouves
    def actualiser(self):
        for widget in self.zone.winfo_children():
            widget.destroy()

        self.resultats = self.controlleur.mes_tournois.rechercher(
            self.recherche.get()
        )

        if not self.resultats:
            ctk.CTkLabel(
                self.zone,
                text="Aucun tournoi trouvé."
            ).pack(pady=10)

            

        # Creer un bouton pour chaque tournoi trouve
        for tournoi in self.resultats:

            if tournoi['enCours']:
                ctk.CTkButton(
                    self.zone,
                    width=510,
                    text=(
                        f"{tournoi['nom']} - "
                        f"{tournoi['categorie']} - "
                        f"Ronde {len(tournoi['rondes'])}"
                    ),
                    command=lambda t=tournoi: self.ouvrir(t)
                    ).pack(pady=4)
            else:



                ctk.CTkButton(
                    self.zone,
                    width=510,
                    text=(
                        f"{tournoi['nom']} - "
                        f"{tournoi['categorie']} - "
                        "Terminé"
                    ),
                    command=lambda t=tournoi: self.ouvrir(t)
                ).pack(pady=4)

    # Ouvrir le tournoi selectionne
    def ouvrir(self, tournoi):
        self.controlleur.tournoi_actuel = tournoi

        self.controlleur.changer_page(
            Page_Gerer_Tournoi
        )


# PAGE POUR GERER LES MATCHS ET LES RONDES SUISSES
class Page_Gerer_Tournoi(ctk.CTkFrame):

    # Initialiser la page de gestion
    def __init__(self, master=None, controlleur=None):
        super().__init__(master, fg_color="white")

        self.controlleur = controlleur
        self.tournoi = controlleur.tournoi_actuel

        #conserver les scores et les choix de matchs
        self.saisies=[]


        self.show_page()

    # Retrouver le nom d'un joueur avec son ID
    def nom_joueur(self, pid):
        if pid is None:
            return "REPOS"

        banque = self.controlleur.mes_participants.banqueParticipant

        for joueur in banque:
            if int(joueur.id) == int(pid):
                return joueur.nom

        return f"Joueur #{pid}"

    # Afficher la page avec les matchs, le classement et le graphique
    def show_page(self):
        # Supprimer les anciens elements avant de les reconstruire
        for widget in self.winfo_children():
            widget.destroy()

        tournoi = self.tournoi
        banque = self.controlleur.mes_tournois

        #reinitialiser les widgets de saisie
        self.saisies = []

        ctk.CTkLabel(
            self,
            text=tournoi["nom"],
            font=("Arial", 20, "bold"),
            text_color="black"
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            self,
            text=(
                f"{tournoi['categorie']} - "
                f"Ronde {len(tournoi['rondes'])}/{tournoi['nbRondes']}"
            ),
            text_color="black"
        ).pack()

        # Creer trois onglets
        onglets = ctk.CTkTabview(
            self,
            width=730,
            height=288
        )
        onglets.pack(pady=3)

        onglets.add("Matchs")
        onglets.add("Classement")
        onglets.add("Graphique")
        onglets.add("Historique")

        # ONGLET MATCHS
        zone = ctk.CTkScrollableFrame(
            onglets.tab("Matchs")
        )
        zone.pack(fill="both", expand=True)

        if not tournoi["rondes"]:
            ctk.CTkLabel(
                zone,
                text="Aucune ronde commencée."
            ).pack()

        elif not self.tournoi["enCours"]:

            ctk.CTkLabel(
                zone,
                text="LE TOURNOI EST TERMINÉ",
                font=("Arial", 18, "bold"),
                text_color="green"
            ).pack(pady=20)
            
        else:
            # Afficher tous les matchs de la ronde actuelle
            for indice, match in enumerate(tournoi["rondes"][-1]):
                ligne = ctk.CTkFrame(zone)
                ligne.pack(fill="x", pady=3)

                self.joueur1 = self.nom_joueur(match["a"])
                self.joueur2 = self.nom_joueur(match["b"])


                #nom premier joueur
                ctk.CTkLabel(
                    ligne,
                    text=self.joueur1,
                    width=135
                ).pack(side="left", padx=3)

                # Donner 2 points automatiquement pour un repos
                if match["b"] is None:
                    ctk.CTkLabel(
                        ligne,
                        text="Repos (+2 points)"
                    ).pack(side="left")

                    self.saisies.append(None)
                    continue

                #Point marque par premier joueur
                score_a=ctk.CTkEntry(
                    ligne,
                    width=45,
                    placeholder_text="Pts"
                )
                score_a.pack(side="left", padx=2)

                #Afficher les anciens score si match enregeistre
                if match.get("points_a") is not None:
                    score_a.insert(0, str(match["points_a"]))

                ctk.CTkLabel(
                    ligne,
                    text=" - "
                ).pack(side="left")


                #Point marque par deuxieme joueur
                score_b=ctk.CTkEntry(
                    ligne,
                    width=45,
                    placeholder_text="Pts"
                )
                score_b.pack(side="left", padx=2)

                # Afficher les anciens score si match enregeistre
                if match.get("points_b") is not None:
                    score_b.insert(0, str(match["points_b"]))

                # Nom 2ieme joueur
                ctk.CTkLabel(
                    ligne,
                    text=self.joueur2,
                    width=135
                ).pack(side="left", padx=3)
                # Choix des resultats possibles
                options = {
                    None: "À jouer",
                    "A": "Victoire joueur 1",
                    "B": "Victoire joueur 2",
                    "N": "Match nul"
                }

                combo = ctk.CTkComboBox(
                    ligne,
                    values=["À jouer","Victoire de: " + self.joueur1, "Victoire de: " + self.joueur2, "Match nul"],
                    width=150,
                    state="readonly"
                )

                # Afficher le resultat deja sauvegarde
                combo.set("À jouer")
                combo.pack(side="left", padx=3)

                # Conserver widgets pour enregistrer la ronde
                self.saisies.append((combo, score_a, score_b , self.joueur1 , self.joueur2))  

        # ONGLET CLASSEMENT
        classement = banque.classement(tournoi)

        zone_classement = ctk.CTkScrollableFrame(
            onglets.tab("Classement")
        )
        zone_classement.pack(fill="both", expand=True)

        # Afficher le classement calcule par Pandas
        for rang, (_, joueur) in enumerate(classement.iterrows(), 1):
            ctk.CTkLabel(
                zone_classement,
                text=(
                    f"{rang}. {self.nom_joueur(joueur['ID'])} | "
                    f"{joueur['Points']} pts | "
                    f"{joueur['V']}V "
                    f"{joueur['N']}N "
                    f"{joueur['D']}D | "
                    f"Buchholz {joueur['Buchholz']}"
                )
            ).pack(anchor="w", pady=3)

        # ONGLET GRAPHIQUE
        # Creer un graphique a partir du classement Pandas
        figure, axe = plt.subplots(figsize=(6, 2.4))

        noms = [
            self.nom_joueur(pid)
            for pid in classement["ID"]
        ]

        points = classement["Points"].tolist()

        axe.barh(
            noms[::-1],
            points[::-1]
        )

        axe.set_xlabel("Points")
        axe.set_title("Classement du tournoi")

        figure.tight_layout()

        # Integrer le graphique Matplotlib dans CustomTkinter
        graphique = FigureCanvasTkAgg(
            figure,
            master=onglets.tab("Graphique")
        )

        graphique.draw()

        graphique.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        plt.close(figure)

        # ONGLET HISTORIQUE DES TOURNOIS
        zone_historique = onglets.tab("Historique")

        # Recuperer seulement les tournois termines
        tournois_termines = {
            t["nom"]: t
            for t in banque.tournois
            if not t["enCours"]
        }

        if not tournois_termines:
            ctk.CTkLabel(
                zone_historique,
                text="Aucun tournoi termine."
            ).pack(pady=20)

        else:
            # Zone pour choisir le tournoi et la ronde
            ligne_choix = ctk.CTkFrame(zone_historique)
            ligne_choix.pack(pady=8)

            ctk.CTkLabel(
                ligne_choix,
                text="Tournoi :"
            ).pack(side="left", padx=5)

            choix_tournoi = ctk.CTkComboBox(
                ligne_choix,
                values=list(tournois_termines.keys()),
                width=190,
                state="readonly"
            )
            choix_tournoi.pack(side="left", padx=5)

            ctk.CTkLabel(
                ligne_choix,
                text="Ronde :"
            ).pack(side="left", padx=5)

            choix_ronde = ctk.CTkComboBox(
                ligne_choix,
                values=["Ronde 1"],
                width=110,
                state="readonly"
            )
            choix_ronde.pack(side="left", padx=5)

           
            # Mettre les matchs et le graphique cote a cote
            contenu = ctk.CTkFrame(zone_historique, fg_color="transparent")
            contenu.pack(fill="both", expand=True, padx=8, pady=3)

            # Repartir l'espace entre deux colonnes
            contenu.grid_columnconfigure(0, weight=1, uniform="historique")
            contenu.grid_columnconfigure(1, weight=1, uniform="historique")
            contenu.grid_rowconfigure(0, weight=1)

            # COLONNE GAUCHE : matchs
            colonne_matchs = ctk.CTkFrame(contenu)
            colonne_matchs.grid(row=0, column=0, sticky="nsew", padx=(0, 4))

            ctk.CTkLabel(
                colonne_matchs,
                text="Matchs de la ronde",
                height=22
            ).pack(pady=(2, 0))

            # Choisir les matchs a afficher
            choix_filtre = ctk.CTkComboBox(
                colonne_matchs,
                values=["Tous les joueurs"],
                width=200,
                height=25,
                state="readonly"
            )
            choix_filtre.pack(pady=3)

            options_filtre = {"Tous les joueurs": None}

            liste_matchs = ctk.CTkScrollableFrame(
                colonne_matchs,
                height=130
            )
            liste_matchs.pack(fill="both", expand=True, padx=4, pady=3)

            # COLONNE DROITE : joueur et graphique
            colonne_graphique = ctk.CTkFrame(contenu)
            colonne_graphique.grid(row=0, column=1, sticky="nsew", padx=(4, 0))

            ligne_joueur = ctk.CTkFrame(
                colonne_graphique,
                fg_color="transparent"
            )
            ligne_joueur.pack(fill="x", pady=3)

            ctk.CTkLabel(
                ligne_joueur,
                text="Joueur :"
            ).pack(side="left", padx=4)

            choix_joueur = ctk.CTkComboBox(
                ligne_joueur,
                values=["Aucun joueur"],
                width=200,
                state="readonly"
            )
            choix_joueur.pack(side="left", padx=4)

            zone_graphique = ctk.CTkFrame(
                colonne_graphique,
                fg_color="white"
            )
            zone_graphique.pack(
                fill="both",
                expand=True,
                padx=4,
                pady=2
            )


            # Afficher les scores de la ronde choisie
            def afficher_matchs(choix=None):

                for widget in liste_matchs.winfo_children():
                    widget.destroy()

                archive = tournois_termines[choix_tournoi.get()]

                if not archive["rondes"]:
                    ctk.CTkLabel(
                        liste_matchs,
                        text="Aucune ronde enregistree."
                    ).pack()
                    return

                numero = int(choix_ronde.get().split()[-1]) - 1
                ronde = archive["rondes"][numero]

                # Recuperer le joueur choisi
                filtre_id = options_filtre.get(choix_filtre.get())

                for match in ronde:

                    # Ignorer les matchs des autres joueurs
                    if filtre_id is not None:
                        if filtre_id not in (match["a"], match["b"]):
                            continue

                    joueur1 = self.nom_joueur(match["a"])

                    if match["b"] is None:
                        texte = f"{joueur1} - REPOS"

                    else:
                        joueur2 = self.nom_joueur(match["b"])

                        score1 = match["points_a"]
                        score2 = match["points_b"]

                        if score1 is None:
                            score1 = "?"

                        if score2 is None:
                            score2 = "?"

                        texte = (
                            f"{joueur1}  {score1} - "
                            f"{score2}  {joueur2}"
                        )

                    ctk.CTkLabel(
                        liste_matchs,
                        text=texte
                    ).pack(pady=5)

            # Afficher l'evolution des points d'un joueur
            def afficher_graphique(choix=None):

                # Effacer l'ancien graphique
                for widget in zone_graphique.winfo_children():
                    widget.destroy()

                archive = tournois_termines[choix_tournoi.get()]

                # Trouver le joueur selectionne
                joueurs = {
                    f"{self.nom_joueur(pid)} (#{pid})": pid
                    for pid in archive["participants"]
                }

                pid = joueurs.get(choix_joueur.get())

                if pid is None:
                    return

                # Calculer les points accumules apres chaque ronde
                points = [0]

                for numero in range(1, len(archive["rondes"]) + 1):

                    tournoi_partiel = {
                        **archive,
                        "rondes": archive["rondes"][:numero]
                    }

                    stats = banque.statistiques(tournoi_partiel)

                    points.append(stats[pid]["points"])

                # Creer le graphique
                figure, axe = plt.subplots(figsize=(3.6, 1.6), dpi=85)

                axe.plot(
                    range(len(points)),
                    points,
                    marker="o"
                )

                axe.set_title(
                    f"Evolution de {self.nom_joueur(pid)}",
                    fontsize=9
                )
                axe.set_xlabel("Ronde", fontsize=8)
                axe.set_ylabel("Points", fontsize=8)
                axe.set_xticks(range(len(points)))
                axe.tick_params(labelsize=8)

                figure.tight_layout()

                # Integrer le graphique dans l'application
                graphique = FigureCanvasTkAgg(
                    figure,
                    master=zone_graphique
                )

                graphique.draw()
                graphique.get_tk_widget().pack(
                    fill="both",
                    expand=True
                )

                plt.close(figure)

            # Actualiser les rondes selon le tournoi choisi
            def changer_tournoi(choix=None):

                archive = tournois_termines[choix_tournoi.get()]

                rondes = [
                    f"Ronde {i}"
                    for i in range(1, len(archive["rondes"]) + 1)
                ]

                choix_ronde.configure(
                    values=rondes or ["Aucune ronde"]
                )

                choix_ronde.set(
                    rondes[0] if rondes else "Aucune ronde"
                )

                # Mettre a jour les joueurs disponibles
                joueurs = [
                    f"{self.nom_joueur(pid)} (#{pid})"
                    for pid in archive["participants"]
                ]

                choix_joueur.configure(values=joueurs)
                choix_joueur.set(joueurs[0] if joueurs else "")

                # Actualiser le filtre selon le tournoi
                options_filtre.clear()
                options_filtre["Tous les joueurs"] = None

                for pid in archive["participants"]:
                    nom = f"{self.nom_joueur(pid)} (#{pid})"
                    options_filtre[nom] = pid

                choix_filtre.configure(
                    values=list(options_filtre.keys())
                )
                choix_filtre.set("Tous les joueurs")

                afficher_matchs()
                afficher_graphique()

            # Actualiser automatiquement les choix
            choix_tournoi.configure(command=changer_tournoi)
            choix_ronde.configure(command=afficher_matchs)
            choix_joueur.configure(command=afficher_graphique)
            choix_filtre.configure(command=afficher_matchs)

            choix_tournoi.set(next(iter(tournois_termines)))
            changer_tournoi()

        # BOUTONS DE NAVIGATION
        boutons = ctk.CTkFrame(
            self,
            fg_color="white"
        )
        boutons.pack(pady=5)

        ctk.CTkButton(
            boutons,
            text="Retour aux tournois",
            width=160,
            command=lambda: self.controlleur.changer_page(
                Page_Rechercher_Tournoi
            )
        ).pack(side="left", padx=10)

        #Enregistrer sans creer une nouvelle ronde a la derniere
        derniere_ronde = (len(tournoi["rondes"]) >= tournoi["nbRondes"])

            #Si le tournois est en cours on veut le bouton, sinon non
        if tournoi["enCours"]:
            self.bouton_enregistrer = ctk.CTkButton(
                boutons,
                text=("Enregistrer la ronde"
                    if derniere_ronde 
                    else "Ronde suivante"),
                width=175,
                command= self.prochaine_ronde
            ).pack(side="left", padx=10)

    # Enregistrer les resultats de la ronde actuelle
    def prochaine_ronde(self):

        self.resultats = list()

        for saisie in self.saisies:
            if saisie is None:
                self.resultats.append(None)

            else:
                combo, score_a, score_b, self.joueur1, self.joueur2 = saisie

                choix = combo.get()

                if choix == "Victoire de: " + self.joueur1:
                    self.resultat = "A"

                elif choix == "Victoire de: " + self.joueur2:
                    self.resultat = "B"

                elif choix == "Match nul":
                    self.resultat = "N"

                else:
                    self.resultat = None

            
                self.resultats.append((
                    self.resultat,
                    score_a.get(),
                    score_b.get()
                ))

        banque = self.controlleur.mes_tournois

        try:
            banque.enregistrer_ronde(
                self.tournoi,
                self.resultats
            )

            for index, saisie in enumerate(self.saisies):
                if saisie is None:
                    continue  # Ignorer les repos

                combo, score_a, score_b, nom_j1, nom_j2 = saisie
                res, s_a, s_b = self.resultats[index]

                # Mettre à jour les caractéristiques des joueurs
                self.participant_1 = self.controlleur.mes_participants.rechercherParticipantNom(nom_j1)
                self.participant_2 = self.controlleur.mes_participants.rechercherParticipantNom(nom_j2)

                if not self.participant_1 or not self.participant_2:
                    continue

                val_a = int(score_a.get()) if score_a.get() else 0
                val_b = int(score_b.get()) if score_b.get() else 0


                # On modifie les points pour / points contre
                self.participant_1.points[0] += val_a
                self.participant_1.points[1] += val_b

                self.participant_2.points[0] += val_b
                self.participant_2.points[1] += val_a

                # Utilisation correcte de 'res' (et non self.resultat)
                if res == "A":
                    self.participant_1.fiche[0] += 1  # Victoire J1
                    self.participant_2.fiche[1] += 1  # Défaite J2
                elif res == "B":
                    self.participant_2.fiche[0] += 1  # Victoire J2
                    self.participant_1.fiche[1] += 1  # Défaite J1
                elif res == "N":
                    self.participant_1.fiche[2] += 1  # Égalité J1
                    self.participant_2.fiche[2] += 1  # Égalité J2


            if len(self.tournoi["rondes"]) < self.tournoi["nbRondes"]:
                banque.prochaine_ronde(self.tournoi)
            

            else:
                messagebox.showinfo(
                    "Tournoi",
                    "Derniere ronde enregistrée"
                )

                #On augmente le nomre de tournois joués
                for index, saisie in enumerate(self.saisies):
                    if saisie is None:
                        continue  # Ignorer les repos

                    combo, score_a, score_b, nom_j1, nom_j2 = saisie
                    res, s_a, s_b = self.resultats[index]
                    self.participant_1 = self.controlleur.mes_participants.rechercherParticipantNom(nom_j1)
                    self.participant_2 = self.controlleur.mes_participants.rechercherParticipantNom(nom_j2)

                    self.participant_1.nbTournoi += 1
                    self.participant_2.nbTournoi += 1



                self.tournoi["enCours"] = False
                banque.sauvegarder()

    



            self.show_page()

        except ValueError as e:
            messagebox.showerror(
                "Erreur",
                str(e)
            )
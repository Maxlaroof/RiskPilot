# RiskPilot

- Toujours inclure l’avancement estimé du projet et les limites restantes ; réponses en français, 5 lignes maximum : ✅ Fait / 🧪 Tests / 📍 Projet / ➡️ Suite / 🤖 Modèle exact et raisonnement minimal adapté.
- Minimiser les tokens totaux : lectures ciblées, outils regroupés, aucun sous-agent, aucune refonte ni dépendance non demandée.
- Petites étapes ; préserver le code ; tests ciblés avant validation. Objectif : zéro dépense personnelle.
- Conserver ce suivi unique ; mise à jour seulement aux jalons significatifs.

## Suivi
- Objectif : projet professionnel Python/LLM/Docker/Azure, zéro dépense personnelle.
- Terminé : moteur financier, backtesting/Kupiec, stress, rapports JSON/TXT, synthèse factuelle, concentration et corrélations validées sur Azure, Docker, CI/GHCR et infrastructure Bicep recréée/testée/nettoyée.
- IA locale : Ollama qwen2.5:3b, client Python, Streamlit et validation structurée des indicateurs ; commentaire expérimental.
- Validation de clôture : 148 tests passent dans une copie du code 3c4c4d3 ; CI 46509332331 et déploiement réussis pour ce commit, santé Azure HTTP 200 le 2026-11-30. Les tests automatisés simulent les services externes ; les essais IA ponctuels ne mesurent pas une fiabilité générale. IA désactivée sur Azure.
- Terminé au jalon observabilité : journalisation publiée ; accès aux logs Azure confirmé dans le portail et Cloud Shell le 2026-11-30 (sortie de démarrage, sans événement d’échec observé).
- Jalon démonstration Azure (2026-11-30) : stress −6,50 %, exports JSON/TXT concordants et refus de l’allocation à 99 % confirmés par l’utilisateur ; échantillon de 499 rendements du 2024-12-03 au 2026-11-30. Dépôt aefb56b ; SHA exact de l’image en cours non relevé.
- Diagnostic IA : essais manuels SPY/IEF/QQQ identiques, conformes au prompt de limites historiques ; variante descriptive non retenue (2 rejets, 1 erreur de sens acceptée), avant le recentrage ultérieur sur la synthèse factuelle.
- Base de référence publiée : 53d6440 ; constats déterministes depuis les métriques non arrondies, 88 tests reporting/client IA confirmés par l’utilisateur.
- Panneau local publié : 75115ab ; affichage et génération confirmés par captures utilisateur.
- Jalon local IA : reformulation chiffrée observée le 2026-11-30 ; 98 tests ciblés confirmés par l’utilisateur. Le paragraphe accepté assimile encore collectivement VaR/ES à des seuils : erreur pour l’ES, non détectée automatiquement. Contrôles numériques conservés, aucune validation sémantique complète.
- Clôture V1 préparée : README avec pitch, trois captures utilisateur antérieures, rapport JSON téléchargé et TXT correspondant vérifié ; aucun changement de code applicatif.
- V1 clôturée : tag v1.0.0 vérifié sur b4c07ee ; CI et déploiement 46511266803 réussis.
- V2 demandée le 2026-12-04 : LLM réellement accessible depuis le site Azure sans le Mac (priorité), sélection/ajout de titres plus intuitifs, design enrichi ; préserver zéro dépense personnelle.
- Premier lot V2 publié : b418248, origine Ollama configurable et drapeau RISKPILOT_LLM_ENABLED ; 116 tests ciblés confirmés par l’utilisateur, CI/déploiement 47679103518 réussis. Aucun modèle distant déployé.
- Budget vérifié le 2026-12-06 : 89,71 EUR de crédits affichés, abonnement Enabled et limite On ; expiration inconnue. Les deux lectures des quotas renvoient value: [] ; ne pas en déduire zéro ou capacité disponible.
- Deuxième lot publié : 9bc4f08, CI et déploiement 47681804530 réussis ; infra/llm.bicep prépare un serveur CPU 2 vCPU/4 GiB interne, 0–1 réplique. Estimation publique EUR 0,2016/heure active hors franchise/taxes/frais annexes, pas un plafond.
- Troisième lot publié (5c29da6) : deploy/llm/Dockerfile et bake-model.sh ; Ollama 0.40.21 figé par digest, qwen2.5:3b téléchargé pendant la construction, licence/notice et empreinte du manifeste conservées. Syntaxe shell vérifiée ; build Linux amd64 réussi le 2026-12-07, taille 5 360 652 698 octets ; génération courte « Bonjour » réussie en 21,84 s sous 2 CPU/4 GiB (émulation Mac). Licence/notice/manifeste présents, conteneur de test arrêté. Cela ne valide pas encore un rapport complet ni la latence Azure. Aucun déploiement ni publication.
- Publication GHCR préparée : workflow manuel publish-llm.yml, reconstruit l’image sur runner amd64, teste un rapport réel via le client sous 2 CPU/4 GiB puis pousse une étiquette SHA et relève le digest. Syntaxes YAML/Bash/Python vérifiées ; workflow non encore exécuté. Dépôt privé : vérifier minutes incluses et paramètres de dépenses GitHub avant lancement manuel, indépendamment des crédits Azure.
- Diagnostic publication (2026-12-07, run 47915901220) : construction réussie, modèle présent et génération CPU en cours, mais timeout client à 120 s ; publication non exécutée. Correction préparée : attente socket 240 s, contrôles inchangés ; rapport complet et latence Azure restent à vérifier.
- Suite V2 : publier puis lancer ce workflow sur main, vérifier son résultat et la visibilité du package avant what-if et essai Azure ; vérifier un rapport complet depuis le site avant activation générale. Ne pas annoncer le LLM public opérationnel avant une réponse réelle depuis le site. Les performances sous émulation Mac ne prédisent pas celles d’Azure.
- Avancement : V1 présentable terminée ; V2 en cours, premier lot livré, backend livré sous forme de template ; image locale construite et génération courte vérifiée, sans inférence distante. Aucun pourcentage V2 avant critères détaillés. Qualité sémantique du commentaire à distinguer du fonctionnement réel du LLM.
- Limite : validation numérique ≠ validation du sens financier ; la nouvelle identité de test n’a pas été utilisée par GitHub Actions.

- Mode pédagogique : fournir le code, son emplacement et les commandes ; aucune modification directe ni publication sans demande explicite.

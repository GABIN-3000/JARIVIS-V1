# 🤖 J.A.R.V.I.S. - Just A Really Very Intelligent System

> Une Intelligence Artificielle complète avec Système de Sécurité Maison Ultra-Avancé 🏠🔐

## 🎯 Vue d'ensemble

J.A.R.V.I.S. est un système d'IA multi-composant intégrant sécurité maison, domotique, Discord Bot et résilience avec :

✅ **Système de Sécurité Avancé**
- Détection Bluetooth + WiFi intelligente
- Alarme multicanal avec code PIN
- Reconnaissance véhicules (plaque/GPS)
- Antivirus réseau 24/7

✅ **Système Vocal Complet**
- TTS avec personnalité adaptative
- Commandes vocales (ex: "Jarvis, Désactivation")
- Annonces automatiques
- Notification audio intelligente

✅ **Domotique Intégrée**
- Contrôle multi-appareil (TV, PC, Lumières, Thermostat)
- Automatisations intelligentes
- Affichage centralisant sur tous les écrans
- Gestion climatique optimisée

✅ **Discord Bot Complet**
- Système de niveaux et XP
- Gestion de tickets de support
- Modération automatique
- Commandes personnalisées

✅ **Intelligence Artificielle**
- Intégration ChatGPT/Claude
- Apprentissage contextualisé
- Mémoire conversationnelle
- Personnalité adaptative

✅ **Résilience & Auto-Repair**
- Détection d'erreurs automatique
- Auto-correction via IA
- Fallback mechanisms
- Health checks 24/7

---

## 🏗️ Architecture Complète

### Système de Sécurité 🔐

```
┌─────────────────────────────────────────┐
│   SÉCURITÉ MAISON AVANCÉE J.A.R.V.I.S.  │
└─────────────────────────────────────────┘
         │                    │
         ▼                    ▼
    ┌──────────┐        ┌──────────┐
    │ Bluetooth│        │  WiFi    │
    │Detector  │        │Detector  │
    └──────────┘        └──────────┘
         │                    │
         └────────┬───────────┘
                  ▼
    ┌─────────────────────────────┐
    │ Device Recognition Engine   │
    │ - Appareils connus          │
    │ - Appareils inconnus        │
    │ - Alertes admin             │
    └─────────────────────────────┘
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
   Alarme      Annonce    Alerte Web
   Vocale      Audio      + Email
```

### Stack Technologique

| Composant | Technologie | Fonction |
|-----------|-------------|----------|
| **Frontend** | React | Dashboard Web |
| **API Gateway** | Node.js Express | Routage central |
| **Discord Bot** | discord.js | Bot Discord |
| **IA/Parole** | Python + ChatGPT/Claude | TTS + IA |
| **Domotique** | Python + MQTT | Contrôle appareils |
| **Sécurité** | Python + Watchdog | Monitoring 24/7 |
| **Bases de Données** | MongoDB, PostgreSQL, Redis | Persistence |
| **Containérisation** | Docker | Déploiement |

---

## 📂 Structure du Projet

```
JARIVIS-V1/
├── backend/
│   ├── discord-bot/          # Bot Discord (discord.js)
│   ├── api/                  # API REST (Express)
│   ├── python/               # Services Python
│   │   ├── ai_engine/        # IA ChatGPT/Claude
│   │   ├── home_automation/  # Domotique MQTT
│   │   ├── tts_service/      # Text-to-Speech
│   │   ├── security/         # Système sécurité
│   │   ├── resilience/       # Auto-repair
│   │   └── requirements.txt
│   └── config/               # Configuration centralisée
│
├── frontend/
│   ├── web-dashboard/        # Dashboard React principal
│   ├── domotique-ui/         # Interface domotique
│   └── shared/               # Composants partagés
│
├── systems/
│   ├── security-monitoring/  # Bluetooth + WiFi Detection
│   ├── vehicle-detection/    # Reconnaissance véhicules
│   ├── antivirus/           # Antivirus réseau
│   ├── voice-system/        # TTS + Voice commands
│   └── emergency-shutdown/  # Système d'urgence
│
├── databases/
│   ├── mongodb/             # Schémas utilisateurs
│   ├── postgresql/          # Logs et historique
│   └── sqlite/              # Cache local
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── INSTALLATION.md
│   ├── SECURITY.md
│   ├── API.md
│   ├── DISCORD_BOT.md
│   └── DOMOTIQUE.md
│
├── docker-compose.yml       # Orchestration Docker
├── .env.example             # Configuration template
└── README.md               # Ce fichier
```

---

## 🚀 Démarrage Rapide

### Prérequis
- Node.js 18+
- Python 3.10+
- Docker & Docker Compose
- Git

### Installation

```bash
# 1. Cloner le repo
git clone https://github.com/GABIN-3000/JARIVIS-V1.git
cd JARIVIS-V1

# 2. Copier la configuration
cp .env.example .env

# 3. Éditer .env (tokens API, etc.)
nano .env

# 4. Lancer avec Docker
docker-compose up -d

# 5. Vérifier l'installation
docker-compose ps
curl http://localhost:3000/api/health
```

**URLs d'accès:**
- 🌐 Web Dashboard: http://localhost:3001
- 📡 API: http://localhost:3000/api
- 🐍 Python Services: http://localhost:8000

---

## 🔐 Système de Sécurité Avancé

### 1️⃣ Détection Bluetooth + WiFi

```
Personne rentre dans le WiFi/Bluetooth
    ↓
J.A.R.V.I.S. détecte l'appareil
    ↓
┌─────────────────────────────┐
│ Vérification base de données│
└─────────────────────────────┘
    ├─→ Appareil connu → ✅ Accès normal
    └─→ Appareil inconnu → 🚨 Alerte Admin
                          ├─→ Email
                          ├─→ Notification Web
                          └─→ Alerte Discord
```

### 2️⃣ Alarme Sécurisée

```
Admin connecté au site web
    ↓
[Entrer code PIN: ****]
    ↓
┌───────────────────────────────┐
│ Activation ALARME             │
├───────────────────────────────┤
│ ✓ Fermeture automatique portes│
│ ✓ Verrouillage appareils      │
│ ✓ Activation caméras          │
│ ✓ Annonce vocale              │
│ ✓ Monitoring réseau           │
└───────────────────────────────┘
```

### 3️⃣ Détection Véhicules

```
Caméra détecte véhicule
    ↓
Reconnaissance plaque (OCR)
    ↓
Vérification position GPS
    ↓
┌──────────────────────────┐
│ Analyse données          │
├──────────────────────────┤
│ Voiture reconnue   → ✅  │
│ Voiture inconnue   → 🚨  │
│ GPS suspect        → ⚠️  │
└──────────────────────────┘
    ↓
Actions automatiques (garage, alarme, etc.)
```

### 4️⃣ Antivirus Réseau 24/7

```
┌──────────────────────────────┐
│ Monitoring Réseau            │
├──────────────────────────────┤
│ • Surveillance trafic        │
│ • Détection intrusions       │
│ • Isolation menaces          │
│ • Logs d'audit               │
│ • Alertes en temps réel      │
└──────────────────────────────┘
```

---

## 🔊 Système Vocal Intelligent

### Commandes Vocales

```javascript
// "Jarvis, active l'alarme"
→ Activation alarme + annonce de confirmation

// "Jarvis, désactivation"
→ Shutdown d'urgence + annonce "Système désactivé"

// "Jarvis, quel est l'état de la maison?"
→ Rapport complet vocalisé

// "Jarvis, affiche ça sur la TV"
→ Image/vidéo envoyée à tous les écrans
```

### TTS Adaptatif

- 🎭 Personnalité changeante selon contexte
- 📊 Ton d'alerte vs ton normal
- 🎵 Annonces musicales
- 🌍 Support multilingue

---

## 🎬 Contrôle Multi-Appareil

### Appareil Supportés

- 💡 Lumières (Philips Hue, LIFX, etc.)
- 📺 Télévisions (LG, Samsung, etc.)
- 💻 Ordinateurs (Wake-on-LAN)
- 🌡️ Thermostats intelligents
- 🚪 Serrures électriques
- 🎥 Caméras de surveillance
- 🔊 Haut-parleurs connectés

### Interface Centralisée

```
Dashboard Web
    ├─ Contrôle en temps réel
    ├─ Automatisations
    ├─ Historique complet
    ├─ Affichage multi-écrans
    └─ Rapports d'énergie
```

---

## 🤖 Système d'Urgence

### "Jarvis, Désactivation"

```
Commande vocale reçue
    ↓
┌─────────────────────────┐
│ EMERGENCY SHUTDOWN      │
├─────────────────────────┤
│ 1. Coupe alarme         │
│ 2. Verrouille portes    │
│ 3. Désactive appareils  │
│ 4. Annonce verbale      │
│ 5. Log audit            │
│ 6. Notifie admin        │
└─────────────────────────┘
    ↓
"Système désactivé - Urgence détectée"
```

---

## 📡 Intégrations

- ✅ Discord (Bot)
- ✅ OpenAI ChatGPT (IA)
- ✅ Anthropic Claude (IA)
- ✅ ElevenLabs (TTS Premium)
- ✅ Google Home (Domotique)
- ✅ Philips Hue (Lumières)
- ✅ MQTT (Appareils génériques)
- ✅ Home Assistant (Hub domotique)
- ✅ AWS/Google Cloud (ML)

---

## 📚 Documentation

- [🏗️ Architecture Détaillée](docs/ARCHITECTURE.md)
- [📦 Guide d'Installation](docs/INSTALLATION.md)
- [🔐 Sécurité & Configuration](docs/SECURITY.md)
- [📡 Documentation API](docs/API.md)
- [🤖 Discord Bot Guide](docs/DISCORD_BOT.md)
- [🏠 Domotique Guide](docs/DOMOTIQUE.md)

---

## 🛣️ Roadmap

### Phase 1: Fondations ✓
- [x] Structure de projet
- [x] Documentation
- [x] Configuration Docker

### Phase 2: Backend (En cours)
- [ ] API REST complète
- [ ] Discord Bot - Niveaux
- [ ] Discord Bot - Tickets
- [ ] Bases de données

### Phase 3: Sécurité 🔐
- [ ] Détection Bluetooth/WiFi
- [ ] Système d'alarme
- [ ] Reconnaissance véhicules
- [ ] Antivirus réseau
- [ ] TTS intégré

### Phase 4: Domotique 🏠
- [ ] Contrôle appareils
- [ ] Automatisations
- [ ] Dashboard domotique
- [ ] Historique complet

### Phase 5: IA & Intelligence 🧠
- [ ] ChatGPT integration
- [ ] Claude integration
- [ ] Learning system
- [ ] Personality engine

### Phase 6: Déploiement 🚀
- [ ] Tests complets
- [ ] Documentation finale
- [ ] CI/CD pipeline
- [ ] Production deployment

---

## 🤝 Contribution

Les contributions sont bienvenues ! Veuillez :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

---

## 📄 Licence

MIT License - Voir [LICENSE](LICENSE) pour les détails

---

## 👤 Auteur

**GABIN-3000** - [@GitHub](https://github.com/GABIN-3000)

---

## 🆘 Support & Issues

Rencontrez un problème ? [Ouvrir une issue](https://github.com/GABIN-3000/JARIVIS-V1/issues)

---

<div align="center">

**🚀 Rejoignez le développement de J.A.R.V.I.S. !**

*Une IA complète pour votre maison intelligente*

</div>

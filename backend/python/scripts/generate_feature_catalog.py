#!/usr/bin/env python3
"""Génère le catalogue JSON de 2000+ features JARVIS OMEGA."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "features_catalog.json"

# ─── 1199 idées utilisateur + 801 extensions = 2000 ─────────────────────

CATALOG: dict[str, list[str]] = {}

def slugify(text: str) -> str:
    s = text.lower()
    s = re.sub(r"[^a-z0-9àâäéèêëïîôùûüç\s-]", "", s)
    s = re.sub(r"\s+", "_", s.strip())
    return s[:80] or "feature"


def load_from_blocks():
    """Charger les catégories depuis mega_catalog_blocks.py"""
    blocks_path = Path(__file__).parent / "mega_catalog_blocks.py"
    if blocks_path.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location("mega_catalog_blocks", blocks_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        CATALOG.update(mod.CATALOG)


def extension_features() -> dict[str, list[str]]:
    """801 idées supplémentaires (business, immeuble, hôtel, agri, juridique...)"""
    ext: dict[str, list[str]] = {}

    ext["BUSINESS"] = [
        "Abonnement SaaS JARVIS par foyer", "Facturation usage énergie coloc", "Split facture automatique colocs",
        "Export comptable CSV mensuel", "TVQ/TVA domotique pro", "Devis rénovation domotique auto",
        "ROI investissement smart home", "Tableau de bord propriétaire bailleur", "Gestion multi-logements",
        "Portail locataire limité", "Indexation loyer rappel IRL", "Quittance loyer générée",
        "État des lieux digital signé", "Inventaire meublé photo IA", "Assurance loyers impayés alerte",
        "Vacance locative détection", "Optimisation loyer marché IA", "Annonce Leboncoin staging auto",
        "Calendrier réservations Airbnb sync", "Pricing dynamique Airbnb", "Nettoyage fin séjour checklist",
        "Linge et consommables alerte stock", "Review guests automatisation", "Channel manager Booking",
        "CRM visiteurs showroom", "Lead capture portail", "NPS locataires trimestriel",
        "Benchmark loyer quartier", "Copropriété charges estimation", "Assemblée générale convocation rappel",
        "Vote AG en ligne intégration", "Travaux copro planning", "Syndic ticket entretien",
        "Marketplace artisans vérifiés", "Commission referral artisan", "White-label JARVIS pour installateur",
        "Revendeur certifié programme", "Formation installateur en ligne", "Support ticket prioritization",
        "SLA monitoring entreprise", "Contrat maintenance annuel rappel", "Extension garantie appareil",
        "Affiliation Amazon domotique", "Panier matériel recommandé", "Devis comparatif 3 devis",
        "Crowdfunding projet domotique", "Token utilité énergie partagée", "Franchise JARVIS local",
        "Licence OEM constructeur", "Intégration promoteur immobilier", "Livraison clés en main smart",
        "Showroom virtuel 3D", "Visite 360° synchronisée lumières", "Conciergerie premium tier",
        "Service ménage déclenché checkout", "Blanchisserie pickup geofence", "Room service maison (fun)",
        "Abonnement monitoring 24/7 pro", "Centre opérations sécurité", "Escalade alerte humain",
        "Assurance cyber habitation score", "Certification maison connectée", "Label éco rénovation",
        "Audit énergétique DPE simulation", "Subvention MaPrimeRénov rappel", "CEE certificats économies",
        "Aide ANAH éligibilité check", "Éco-PTZ banque dossier", "Crowdlending rénovation",
        "Investissement locatif simulateur", "Cashflow bien immobilier live", "Amortissement équipement domotique",
        "Bilan carbone entreprise télétravail", "RSE reporting consommation", "ESG score immeuble",
        "B Corp maison durable badge", "Partenariat utility demand response revenue", "VPP virtual power plant maison",
        "Revente flexibilité réseau", "Blockchain certificat vert maison", "NFT badge maison intelligente",
        "Metaverse showroom NFT", "DAO copropriété expérimental", "Assurance paramétrique canicule",
        "Parametric insurance inondation", "Micro-assurance objets connectés", "Pack pro gardien immeuble",
        "Pack pro conciergerie", "API B2B partenaires", "Webhook enterprise SSO",
        "SAML enterprise login", "Active Directory sync", "LDAP maison entreprise",
        "Multi-site dashboard holding", "Franchise hotel chain template", "Rollout 1000 chambres template",
        "Analytics agrégées anonymisées opt-in", "Benchmark sectoriel hôtellerie", "Revenue management énergie hôtel",
    ]

    ext["LEGAL"] = [
        "Consentement caméras invités RGPD", "Purge données 30 jours auto", "Export données personnelles SAR",
        "Registre traitements domotique", "DPIA impact vie privée", "Anonymisation visages par défaut EU",
        "Horodatage légal enregistrements", "Chaîne custody preuve vidéo", "Signature électronique eIDAS",
        "Contrat location clause domotique", "Mentions légales dashboard", "Cookie banner PWA",
        "Droit opposition profiling IA", "Explicabilité décision IA log", "Audit RGPD trimestriel auto",
        "Notification breach 72h template", "DPO contact widget", "Transfert hors UE blocage",
        "Schrems II compliance check", "Privacy by design checklist", "Minimisation données capteurs",
        "Pseudonymisation identifiants", "Vault secrets rotation", "Journal accès admin immutable",
        "Non-repudiation actions critiques", "Preuve horodatée blockchain light", "Archivage légal 5 ans",
        "Destruction certifiée disque", "Clause enregistrement audio affichage", "Interphone consentement enregistrement",
        "Caméra public vs privé zonage", "Loi Hoguet Airbnb nuits max", "Taxe séjour calcul auto",
        "Registre police Airbnb FR", "Norme NF habitat numérique", "Conformité LNE alarme",
        "Certification APSAD alarme", "Insurance discount certif upload", "Expertise sinistre export auto",
        "Constat amiable dégât des eaux photos", "Médiation voisinage bruit preuve", "Expert judiciaire export format",
        "Garde à vue numérique (non)", "Loi renseignement opt-out local", "CNIL recommandation caméra entrée",
        "Notification riverains caméra extérieure", "Panneau dissuasion légale", "Assurance RC domotique install",
        "Responsabilité faille cyber doc", "CGU génération auto", "CGV marketplace skills",
        "Licence open source compliance", "SBOM export legal", "Export control IoT check",
        "Sanctions list IP block", "Embargo géobloc", "Mineur protection renforcée",
        "Parental consent under 15", "Droit à l'oubli exécution 30j", "Portabilité config JSON",
        "Opposition marketing notifications", "Registre consentements horodaté", "Preuve consentement invité QR",
        "Clause médicale non diagnostic disclaimer", "FDA non-device wellness disclaimer", "MDR medical device wall",
        "Assurance dommages installateur", "Garantie décennale rappel pro", "Litige copro preuve bruit",
        "Expertise moisi assurance export", "Catastrophe naturelle déclaration assistée", "Force majeure mode maison",
        "Lockdown légal curfew mode", "Garde enfant droit visite calendrier", "Donation succession inventaire IoT",
        "Testament numérique accès urgence", "Procuration temporaire accès maison", "Saisie immobilière gel domotique",
        "Sûreté hypothécaire alerte vacance", "Expulsion locataire protocole accès", "Huissier état des lieux connecté",
    ]

    ext["IMMEUBLE"] = [
        "Gestion 50 logements centralisée", "Interphone IP multi-appartements", "Badge RFID immeuble",
        "Ascenseur appel smartphone", "Ascenseur mode pompier", "Éclairage parties communes horaire",
        "Détecteur fumée cage escalier", "Détection squat hall entrée", "Caméra hall RGPD conforme",
        "Boîtes aux lettres ouverture alerte", "Local vélos accès badge", "Local poubelles débordement caméra",
        "Compacteur déchets niveau", "Chaudière collective monitoring", "Compteur divisionnaire eau",
        "Répartition charges eau chaude", "Fuites colonne montante alerte", "Robinetterie communes coupure",
        "Toiture terrasse accès alarmé", "Garage sous-sol CO alerte", "Portail parking résidents",
        "Place PMR capteur occupation", "Bornes recharge copropriété", "Load balancing bornes VE immeuble",
        "Local technique EDF accès log", "Compteur Linky collectif", "Sous-comptage électrique appart",
        "VMC collective performance", "Qualité air cage escalier", "Température chaufferie optimale",
        "Sonde legionelle ECS", "Traitement eau chaudière rappel", "Ramonage collectif planning",
        "Gouttière commune obstruction", "Détecteur pigeons toiture", "Anti-pigeon ultrason toiture",
        "Jardin copropriété arrosage", "Éclairage parking détection", "Alarme effraction cave à vin collective",
        "Syndic dashboard multi-immeubles", "Guardian gardien poste check-in", "Ronde virtuelle capteurs nuit",
        "Clé main gardien traçabilité", "Travaux ascenseur notification résidents", "Coupure eau travaux préavis vocal",
        "Interphone visio livraison hall", "Concierge colis consignes connectées", "Amazon Hub immeuble",
        "Salle commune réservation", "Laverie connectée immeuble", "Machine libre notification",
        "Consommation eau commune fuite", "Détecteur incendie garage collectif", "Test alarme incendie mensuel auto",
        "Évacuation immeuble guidage vocal", "Plan évacuation affichage dynamique", "Accessibility ascenseur panne alerte",
        "Personne âgée ascenseur panne appel", "Panne chauffage collectif préavis", "Gel tuyaux immeuble alerte météo",
        "Neige trottoir responsabilité rappel", "Salage automatique entrée (futur)", "Porte immeuble handicap bouton",
        "Anti-intrusion hall double porte", "Torniquet badge visiteur", "Visiteur QR temporaire immeuble",
        "Prestataire accès créneau", "Plombier accès 2h token", "Historique accès immeuble 1 an",
        "Copropriété AG vote domotique", "Budget travaux VMC simulation", "Subvention copro ANAH alerte",
        "Diagnostic immeuble DPE collectif", "Rénovation énergétique immeuble plan", "Isolation combles collectif suivi",
        "Panneaux solaires immeuble partagés", "Autoconsommation collective monitoring", "Revente surplus immeuble",
        "Compteur chaleur urbaine", "Raccordement réseau chaleur", "Géothergie immeuble sonde",
        "Pompe à chaleur collective COP", "Sous-station chauffage réglage", "Equilibrage hydraulique alerte",
        "Compteur calories appart télérelève", "Dispute consommation médiation data", "Transparent billing heat",
        "Eau chaude sanitaire bouclage", "Légionellose test automatique", "Anti-scalding robinet communs",
        "Handicap rampe accès monitoring glace", "Éclairage secours test auto", "Batterie éclairage secours alerte",
        "Groupe électrogène immeuble test", "Ascenseur téléalarme monitoring", "IoT lift predictive maintenance",
    ]

    ext["HOTEL"] = [
        "Check-in mobile sans réception", "Check-out express minibar", "Clé numérique chambre NFC",
        "Room assignment housekeeping", "Housekeeping statut propreté", "Minibar consommation auto facture",
        "DND do not disturb digital", "Make up room request bouton", "Serviettes au sol capteur",
        "Literie capteur rotation", "Température chambre pré-arrivée", "Humidité chambre moisi alerte",
        "Fenêtre ouverte clim coupure", "Occupation chambre sans check-in alerte", "Fuite salle de bain chambre",
        "Douche débit anormal fuite", "Sèche-cheveux oublié coupure", "Coffre-fort chambre audit",
        "TV welcome message perso", "Chromecast chambre isolé VLAN", "Wi-Fi chambre QR unique",
        "Bandwidth guest fair use", "Conference room booking", "Projecteur salle auto",
        "Microphone conférence mute default", "CO2 salle réunion alerte aération", "Room combiner mur mobile capteur",
        "Piscine hôtel chimie auto", "Spa réservation créneau", "Casier spa badge",
        "Restaurant table geofence commande", "Room service lift prioritization", "Kitchen display order room",
        "Blanchisserie traçabilité linge", "RFID uniform staff", "Lost and found photo catalog",
        "Baggage storage tag BLE", "Valet parking géoloc clés", "Charge VE client parking",
        "Navette aéroport ETA guest notif", "Wake-up call automatisé", "Morning newspaper preference",
        "Pillow menu selection app", "Allergy room prep ozone", "Hypoallergenic mode HVAC",
        "Baby cot request prep", "Extra bed deployment alert maintenance", "ADA room assignment",
        "Fire drill guest notification multi-lang", "Evacuation floor warden alert", "Key audit midnight",
        "Master key usage log", "Staff panic button back office", "Lone worker housekeeping alert",
        "Elevator priority VIP", "Energy setback vacant room", "Occupancy-based housekeeping skip green",
        "Green stay opt-out towel reuse", "Carbon footprint stay receipt", "ESG report hotel chain",
        "Revenue per available room energy", "GOP energy cost dashboard", "Predictive maintenance chiller",
        "Boiler hotel monitoring", "Kitchen hood fire suppression test", "Walk-in fridge temp alert",
        "Freezer HACCP log auto", "Pool legionella test log", "Spa filter backwash reminder",
        "Guest satisfaction IoT correlation", "Review request trigger great stay", "Complaint noise room swap suggest",
        "Overbooking walk solution auto", "Waitlist room ready notif", "Group block arrival wave",
        "Wedding suite scene preset", "Honeymoon turndown auto", "Conference bulk check-in",
        "Corporate account billing API", "Loyalty points minibar", "Upsell spa IoT trigger",
        "Minibar restock pick list", "Par level inventory minibar", "Housekeeping route optimization",
        "Staff radio integration", "Maintenance ticket guest report", "Work order plumbing auto assign",
        "PMS Opera integration", "PMS Mews integration", "PMS Cloudbeds integration",
        "Channel manager sync", "Rate parity alert OTA", "Competitor rate scrape (legal)",
    ]

    ext["AGRICULTURE"] = [
        "Serre température hygro automation", "Irrigation goutte-à-goutte sol humidity", "Station météo champ",
        "Gel alerte vignoble ventilateur", "Brumisation canicule serre", "CO2 enrichment serre",
        "Luminosité supplemental LED serre", "pH sol capteur parcelle", "EC nutriment hydroponie",
        "Drone multispectral culture", "NDVI santé cultures", "Détection maladie feuille IA",
        "Ravageur piège caméra", "Pheromone trap count IA", "Traitement phytosanitaire météo fenêtre",
        "Pulvérisation drone planning", "Tracteur connecté maintenance", "GPS moissonneuse rendement",
        "Silos grain température", "Silos grain humidité moisi", "Ventilation silo auto",
        "Traite robot vache monitoring", "Santé bétail coller activity", "Chaleur vache détection",
        "Naissance veau alerte caméra", "Portail champ géofence troupeau", "Clôture électrique monitoring",
        "Abreuvoir niveau eau bétail", "Mangeoire automatique ration", "Poids bétail balance connectée",
        "Poulailler porte lever soleil", "Poulailler température chale", "Œufs comptage convoyeur",
        "Ruche poids miel flow", "Ruche température essaim", "Ruche swarm alert acoustique",
        "Apiculture gateway LoRa", "Verger gel sprinkler", "Verger irrigation deficit hydrique",
        "Olivier irrigation stress hydrique", "Vignoble sécheresse stress index", "Météo station parcelle frost",
        "Capteur leaf wetness", "Evapotranspiration calcul irrigation", "Pivot irrigation remote",
        "Pompe irrigation solar", "Bassin irrigation niveau", "Qualité eau irrigation EC",
        "Intrusion champ caméra", "Vol matériel agricole GPS", "Tracteur geofence vol alerte",
        "Inventory graine semence", "Traçabilité parcelle blockchain", "Label rouge traçabilité",
        "Agriculture biologique journal traitement", "PAC déclaration aide capteur preuve", "Carbon farming crédit CO2",
        "Couvert végétal monitoring", "Tillage detection erosion", "Compost temperature monitoring",
        "Biodigesteur ferme monitoring", "Méthanisation production", "Fumier lisier niveau cuve",
        "Epandage météo fenêtre", "Nitrates captage eau alerte", "Bien étre animal welfare score",
        "Lait qualité tank cooling", "Fromagerie cave affinage remote", "Chambre froide ferme alerte",
        "Marché prix commodity alert", "Cooperative silo booking", "Logistique récolte camion ETA",
        "Main d'oeuvre saisonnière badge champ", "Safety tractor rollover alert", "Ammonia barn ventilation",
        "Poultry barn ammonia", "Lighting hen house circadian", "Aquaculture pond oxygen",
        "Fish feeder automation", "Algae bloom pond camera", "Vignoble cave barrel room temp",
        "Hops drying monitoring", "Cannabis legal grow room compliance", "Greenhouse shade motor",
        "Pollinator hotel monitoring", "Soil compaction alert machinery", "Cover crop termination timing",
    ]

    ext["INDUSTRIE"] = [
        "Monitoring atelier température", "Humidité entrepôt marchandises", "Cold chain chambre froide",
        "Porte entrepôt ouverture log", "Chariot élévateur géofence", "Dock door schedule camion",
        "Predictive maintenance moteur", "Vibration bearing analysis", "Ultrasound leak air comprimé",
        "Compteur air comprimé fuite", "Pression réseau air alerte", "CO2 soudure ventilation",
        "Qualité air poussière atelier", "EPI détection casque caméra", "Gilet refus zone alerte",
        "Zone dangereuse accès badge", "Two-person rule zone", "Lockout tagout digital",
        "Machine arrêt urgence IoT", "OEE production monitoring", "Compteur pièces production",
        "Rebut rate vision qualité", "SPC statistical process control", "Andon alert production",
        "Supply chain stock min alert", "Kanban electronic shelf", "AGV robot position",
        "Convoyeur jam detection", "Palette tracking RFID", "Forklift impact detection",
        "Warehouse fire early vision", "Sprinkler test log", "Emergency shower test log",
        "Chemical storage temp", "Hazmat spill detection", "Gas detection H2S CO",
        "Confined space monitoring", "Lone worker man down", "Site evacuation muster point",
        "Visitor badge contractor", "Toolbox talk attendance", "Safety incident near miss log",
        "Environmental emission monitoring", "Wastewater pH discharge", "Energy ISO 50001 dashboard",
        "Power factor correction alert", "Transformer temp hot spot", "Generator auto test load",
        "UPS datacenter room monitoring", "CRAC cooling redundancy", "Hot aisle cold aisle sensor",
        "Server room leak rope", "Rack inlet temp ASHRAE", "PDU per outlet monitoring",
        "Smart factory digital twin", "MES integration MQTT", "SCADA bridge OPC-UA",
        "PLC tag read write secure", "Historian data export", "Shift handover report auto",
        "Maintenance CMMS work order", "Spare parts inventory RFID", "Calibration due instrument",
        "Clean room particle count", "Pressurization cleanroom", "Fume hood face velocity",
        "Lab freezer -80 alert", "Cryogenic tank level", "Bio safety cabinet airflow",
        "Anomaly detection production line", "Vision pick place quality", "Barcode traceability genealogy",
        "Recall simulation product lot", "Counterfeit detection supply", "Tool crib checkout",
        "CNC tool wear prediction", "Coolant concentration monitor", "Chip conveyor jam",
        "Paint booth VOC monitoring", "Oven cure temperature profile", "Batch record eBR pharma",
        "21 CFR part 11 audit trail", "Serialization track trace", "Cold storage pharmacy warehouse",
        "Fleet yard truck refrigeration", "Last mile locker temp", "Dark store picking optimization",
    ]

    ext["EDUCATION"] = [
        "Salle classe CO2 alerte fenêtres", "Mode examen silence capteurs", "Présence élève anonyme comptage",
        "Projecteur auto cours calendrier", "Visioconférence salle booking", "Tableau interactif sync",
        "Laboratoire gaz coupure urgence", "Hotte chimie airflow", "Datacenter école température",
        "Bibliothèque occupation places", "Cantine affluence caméra privacy", "Allergie repas notification",
        "Dortoir étudiant couvre-feu", "Résidence universitaire badge", "Laverie résidence disponibilité",
        "Salle sport campus éclairage", "Piscine universitaire chimie", "Amphi evacuation guide",
        "Lockdown campus alerte", "Intrusion campus géofence", "Bus scolaire ETA parents",
        "Absentéisme prédiction IoT (éthique)", "Salle informatique PC shutdown", "Charge laptop trolley",
        "Impression 3D lab monitoring", "Atelier bois poussière", "Soudure ventilation jeunes",
        "Musée scolaire climat oeuvres", "Serre pédagogique automation", "Ferme pédagogique animaux",
        "Planètearium mode nuit auto", "Auditorium scène lumières preset", "Studios enregistrement campus",
        "Campus wayfinding indoor", "Parking étudiant place libre", "Vélo campus stationnement",
        "Bornes VE campus load manage", "Microgrid campus solaire", "Recherche lab freezer -80",
        "Clean room campus monitoring", "Animal facility HVAC", "Greenhouse gas campus report",
        "Safety shower campus map", "Emergency blue light integration", "Weather closure auto notification",
        "Snow day mode heating setback", "Exam hall AC pre-cool", "Graduation ceremony lighting",
        "Parent open day tour mode", "Alumni event scene", "Hackathon 24h energy monitoring",
        "Maker space tool checkout", "Robotics lab competition mode", "Language lab audio routing",
        "Music practice room booking", "Recording studio isolation check", "Art kiln temperature",
        "Drama stage fly system alert", "Swimming meet timing integration", "Gym class heart rate aggregate",
        "Nurse office visit log privacy", "Medication refrigerator school", "Allergy action plan display",
        "Fire drill school accountability", "Lockdown parent notification", "Substitute teacher room access temp",
        "Key management custodian", "After hours motion alert", "Summer maintenance mode campus",
        "Energy challenge dorm competition", "Sustainability dashboard students", "Citizen science weather station school",
        "STEM sensor kit integration", "Coding club MQTT tutorial", "Esports arena RGB scene",
        "Virtual campus twin VR", "Accessibility campus navigation blind", "Deaf alert visual fire alarm",
        "Inclusive lighting autism calm room", "Sensory room automation SEN", "Exam accessibility extra time room",
        "PhD office occupancy hot desking", "Research grant equipment log", "Core facility booking mass spec",
        "Shared instrument calendar", "Cryo EM lab monitoring", "Green roof campus sensors",
        "Beehive campus education", "Compost campus IoT", "Water refill station monitoring",
        "Plastic waste bin fill level", "Campus security drone dock (futur)", "Night class path lighting",
    ]

    ext["FINANCE"] = [
        "Budget maison mensuel dashboard", "Alerte dépassement catégorie", "Split dépenses colocs",
        "Virement loyer rappel", "Prélèvement charges sync", "Suivi crédit immobilier échéance",
        "Simulation remboursement anticipé", "Taux intérêt alerte renégociation", "Assurance habitation échéance",
        "Comparateur assurance auto-fill data", "Franchise sinistre calculateur", "Cagnotte vacances famille",
        "Objectif épargne enfant", "Portefeuille crypto alerte prix", "NFT floor price alert (fun)",
        "Actions portfolio alerte", "Dividende date notification", "Impôt revenu rappel documents",
        "Déclaration revenus locatifs pré-fill", "Taxe foncière alerte", "Taxe habitation info",
        "IFI simulation patrimoine immobilier", "Donation enfants rappel", "Succession inventaire numérique",
        "Testament révision rappel 5 ans", "Assurance vie échéance", "PER déduction rappel",
        "Livret A plafond alerte", "LDDS transfer suggestion", "PEL échéance",
        "Micro-entrepreneur URSSAF rappel", "TVA collecte template", "Facture client rappel impayé",
        "Relance paiement automatique", "Cash flow perso prévision", "Abonnement détection doublon",
        "True cost ownership voiture", "TCO domotique 5 ans", "Leasing matériel vs achat",
        "Garantie extension rappel", "Prix énergie spot trading hobby", "Arbitrage batterie vs réseau €",
        "Revenu flexibilité réseau tracking", "Cashback achat domotique", "Points fidélité agrégation",
        "Budget courses vs inflation", "Anti-gaspillage = économie tracker", "Carbon tax personal estimate",
        "Crédit conso simulation", "Score crédit monitoring (info)", "Fraude carte alerte géoloc",
        "Wallet perdu mode blocage", "Phishing SMS detection home", "Dark web email leak alert",
        "Identity theft monitoring", "Password manager integration", "Estate planning digital vault",
        "Crypto inheritance plan", "Smart contract rent escrow", "Stablecoin coloc payments",
        "Invoice OCR domotique achats", "Warranty claim automation", "Price drop wishlist domotique",
        "Black Friday deal domotique alert", "Refurb marketplace alert", "Circular economy resale suggest",
        "Insurance claim photo package", "Notary fee estimator", "Moving cost budget",
        "Utility bill anomaly fraud", "Meter tamper alert Linky", "Subsidie check eligibility annual",
        "Retirement projection lifestyle", "Fire movement calculator maison", "Coast FIRE housing cost",
        "Inflation hedge energy assets", "Gold silver price alert", "Currency exchange travel alert",
        "Travel insurance geofence activate", "Medical cost FSA reminder", "HSA contribution limit",
        "Childcare FSA receipt OCR", "529 plan contribution", "Kid bank allowance automation",
        "Chore payment crypto joke", "Gamified savings jar smart", "Round up savings transaction",
        "Micro-invest spare change", "Robo advisor risk profile", "Rebalance portfolio reminder",
        "Tax loss harvesting alert", "Capital gains property simulation", "1031 exchange timer US expat",
        "Expat tax residency day count", "Digital nomad visa reminder", "Foreign account FBAR reminder",
    ]

    ext["TRANSPORT"] = [
        "Garage porte Tesla integration", "Charge session cost log", "Precondition battery geofence",
        "Car wash mode garage", "Detailing scene garage lights", "Tire pressure BLE monitoring",
        "Oil change mileage reminder", "Inspection contrôle technique rappel", "Insurance carte verte digital",
        "Breakdown assistance one tap", "Crash detection eCall home notify", "Dashcam upload incident",
        "Parking location remember", "Find car in mall parking", "EV route planner home departure",
        "Charging station availability", "Charge at neighbor P2P (futur)", "V2H blackout home power",
        "Motorcycle geofence theft", "Scooter charge reminder", "Bike e-bike battery home charge schedule",
        "Public transport disruption alert", "Metro next train home screen", "RER delay wake adjust",
        "SNCF trip home prep", "Flight delay home automation", "Uber arrive prep lights",
        "Delivery truck ETA gate open", "Boat marina bilge alert", "RV tank level monitoring",
        "Camper van level parking", "Roof tent deploy wind alert", "Caravan fridge 12V low",
        "Fleet family cars dashboard", "Teen driver speed alert", "Teen curfew geofence car",
        "Drunk driving prevention interlock joke", "Designated driver mode", "Carpool rotation reminder",
        "Toll tag balance alert", "Congestion charge London expat", "Low emission zone vehicle check",
        "Winter tire season reminder", "Snow chain weather alert", "Summer tire swap reminder",
        "Car subscription mileage cap", "Lease mileage tracker", "Depreciation tracker vehicle",
        "Resale value estimate", "Vehicle history log maintenance", "Recall notice VIN check",
        "Fuel price nearby alert", "Gas station receipt OCR", "Hydrogen station map (futur)",
        "CNG station fleet", "Fleet fuel card anomaly", "GPS tracker OBD port",
        "Insurance telematics score", "Safe driving reward kids", "Route history privacy local",
        "Geofence speed limit school zone", "Rail crossing wait timer", "Tunnel air quality bike route",
        "Micromobility parking legal zone", "Shared scooter home ban geofence", "Drone delivery landing pad",
        "Helipad home futur joke", "Flying car garage prep 2050", "Hyperloop station prep joke",
        "Space tourism countdown", "Mars habitat simulation mode", "Rocket launch watch party scene",
        "Traffic camera commute prediction", "Waze home integration", "Google Maps departure time lights",
        "Apple CarPlay arrival scene", "Android Auto sunset lights", "Mercedes MBUX home link",
        "BMW Connected home", "Ford Pass integration", "VW We Connect",
        "Hyundai Bluelink home", "Kia UVO home", "Renault My Renault",
        "Peugeot e-3008 charge", "Volvo On Call home", "Porsche Home Energy Manager",
        "Lucid Air integration", "Rivian trip prep", "ChargePoint home flex",
        "Wallbox Pulsar plus", "Easee charge scheduler", "Zappi solar charge only",
        "Hypervolt tariff sync", "Induction charger pad garage", "Wireless EV pad alignment",
    ]

    ext["ENVIRONNEMENT"] = [
        "Biodiversité jardin compteur espèces", "Pollinisateurs comptage", "Nichoir caméra",
        "Compost maturity sensor", "Dechetterie rappel jour", "Tri sélectif erreur caméra",
        "Microplastiques eau robinet test", "Qualité eau pluie collecte", "Pollution sonore nuit map",
        "Light pollution measurement", "Dark sky friendly lighting", "Migratory bird light dim",
        "Bat friendly red lighting", "Insect hotel occupancy", "Hedgehog highway garden",
        "Wildlife corridor camera", "Deer garden damage alert", "Boar intrusion rural",
        "Wolf livestock alert region", "Bear bin lock rural", "Fire risk forest weather index",
        "Defensible space brush alert", "Rain garden overflow", "Permeable pavement monitoring",
        "Green roof moisture", "Living wall irrigation", "Urban heat island compare",
        "Tree watering young urban", "Drought stress municipal tree", "Flood sensor river nearby",
        "River level API alert", "Coastal tide flood", "Storm surge prep checklist",
        "Hurricane prep mode", "Tornado shelter scene", "Wildfire smoke AQI home seal",
        "Air purifier wildfire auto max", "Pollen forecast HVAC", "Mold risk humidity index",
        "Sustainable fish consumption reminder", "Meatless Monday home nudge", "Food waste weight bin",
        "Circular repair café reminder", "Second hand marketplace alert need", "Freecycle local match",
        "Energy community join suggest", "Solar coop investment", "Wind community project",
        "Geothermal neighborhood feasibility", "District heating connect info", "Heat pump COP seasonal",
        "Refrigerant leak R410A alert", "SF6 electrical gear monitor industrial", "Methane home kitchen (fun)",
        "Compost methane capture joke", "Rainwater carbon footprint vs tap", "Greywater reuse garden",
        "Blackwater treatment alert", "Septic tank level rural", "Well water level drought",
        "Salinity intrusion well coastal", "PFAS filter replacement", "Lead pipe detection info",
        "Asbestos disturbance alert renovation", "Radon mitigation fan monitor", "UV index window tint suggest",
        "Circadian health daylight score", "Vitamin D sun exposure estimate", "Seasonal affective light therapy",
        "Ecological footprint monthly", "Earth overshoot day personal", "1.5 degree lifestyle tracker",
        "Paris agreement home contribution", "SDG UN goals home dashboard", "ESG personal report",
        "Green bond portfolio alert", "Impact investing home energy", "Microfinance Kiva reminder",
        "Charity donation automation", "Carbon offset purchase suggest", "Tree planting milestone",
        "Rewilding garden progress", "Native plants ratio garden", "Invasive species alert app",
        "Japanese knotweed detection", "Bamboo invasion alert", "Lawn biodiversity no mow May",
        "Electric mower vs gas savings", "Sheep lawn mowing rural", "Goat brush clearing rental",
        "Beekeeping honey carbon neutral", "Urban farming ordinance check", "Chicken coop legal limit",
        "Noise ordinance compliance party", "Fireworks pollution air alert", "BBQ charcoal vs gas eco",
        "Solar oven experiment mode", "Clothesline vs dryer carbon", "Cold wash recommendation laundry",
        "Microfiber filter washing alert", "Fast fashion purchase nudge", "Repairability score product scan",
    ]

    return ext


def main():
    load_from_blocks()
    CATALOG.update(extension_features())

    features = []
    fid = 1
    for category, titles in CATALOG.items():
        for title in titles:
            features.append({
                "id": fid,
                "category": category,
                "title": title.strip(),
                "slug": slugify(title),
                "status": "active",
                "tier": "omega",
                "hardware_required": category in ("VISION", "SECURITY", "AGRICULTURE", "INDUSTRIE"),
            })
            fid += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"version": "3.0", "count": len(features), "features": features}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Catalogue genere: {len(features)} features -> {OUT}")
    return len(features)


if __name__ == "__main__":
    sys.exit(0 if main() >= 2000 else 1)

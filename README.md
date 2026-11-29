[English description below](#-faber-itc-for-home-assistant-1)

# 🔥 Faber ITC for Home Assistant

Steuere deinen Faber Kamin **komplett lokal** über Home Assistant – schnell, zuverlässig und ohne Cloud. Die Integration verbindet sich direkt über TCP (Port 58779) mit dem ITC-Controller im Netzwerk.

Kompatibel mit allen Kaminen mit der **Faber ITC-Steuereinheit** – das sind **Gaskamine** (z. B. Faber Aspect Premium) ebenso wie die **e-MatriX-Elektrokamine** (von der Community bestätigt ([#1](https://github.com/konkz/home-assistant-faber-itc/issues/1), danke @daan04):

> **Hinweis zur Marke Faber:** Die Marke Faber wurde eingestellt – Faber-Produkte werden nicht mehr hergestellt (faberfires.com). Der Faber e-MatriX wird als **Dimplex e-MatriX** unter der Marke Dimplex weitergeführt. Ob die Integration mit den Nachfolgegeräten funktioniert, ist **nicht geprüft** – eine Weiterentwicklung dafür sollte in einem eigenen Repo durch Community-Mitglieder mit dem entsprechenden Gerät erfolgen.

---

### ✨ Funktionen
- **Auto-Discovery:** Der Controller wird automatisch im Netzwerk gefunden.
- **Ein/Aus:** Kamin schalten inkl. Anzeige von Zünd- und Abschaltvorgang.
- **Flammensteuerung:** 5 Stufen inkl. permanenter Zündflamme, Brenner schmal/breit.
- **Flammenhöhe in Prozent:** `number`-Entität (0–100 % in 25-%-Schritten). 0 % = aus; bei ausgeschaltetem Kamin zündet er und stellt die Höhe danach ein.
- **Thermostat:** `climate`-Entität, regelt die Flammenhöhe nach der Raumtemperatur. Sie zündet und löscht den Kamin nie selbst und tritt zurück, sobald jemand die Flamme von Hand verstellt.
- **Träges Feedback abgefangen:** Der Controller meldet neue Zustände erst nach bis zu 40 s – die UI zeigt „Zündet …“ / „Geht aus …“ bzw. den angeforderten Wert statt zurückzuspringen.
- **Eigene Karte:** `custom:faber-itc-card` mit Drehregler (siehe unten).

---

### 📦 Installation

> Benötigt Home Assistant **2026.11 oder neuer**.

**Home Assistant Marketplace** (ab Home Assistant 2026.11; ersetzt HACS): Das Repo ist nicht im Katalog, daher einmalig als eigenes Repository hinzufügen:

1. **Einstellungen → Marketplace** öffnen (nur für Administratoren; beim ersten Hinzufügen richtet HA eine rein lesende GitHub-Verbindung ein).
2. Oben rechts **„Aus Link hinzufügen“** wählen.
3. GitHub-Link eintragen:

```
https://github.com/konkz/home-assistant-faber-itc
```
4. **Hinzufügen** – der Typ (Integration) wird automatisch erkannt; falls gefragt wird, **Integration** wählen.
5. Repository öffnen → **Installieren**. Falls ein Neustart nötig ist, meldet sich Home Assistant (der Repairs-Hinweis kann den Neustart direkt ausführen).

**Ältere Home-Assistant-Versionen (bis 2026.10):** weiterhin HACS nutzen – drei Punkte → „Benutzerdefinierte Repositories“ → URL oben eintragen, Kategorie **Integration** → installieren → Home Assistant neu starten.

**Manuell:** Ordner `custom_components/faber_itc` in dein HA-Verzeichnis kopieren und neu starten.

---

### ⚙️ Einrichtung
1. **Einstellungen → Geräte & Dienste** öffnen.
2. Die Integration wird automatisch gefunden – oder „Hinzufügen“ → **Faber ITC** suchen.
3. Bestätigen, fertig. ✅

---

### 🎛️ Optionen

Unter **Einstellungen > Geräte & Dienste > Faber ITC > Konfigurieren**:

- **„0 % schaltet den Kamin aus“** (Standard **an**): Flammenhöhe 0 % schaltet den Kamin komplett aus – passend für Elektro-Kamine (z. B. e-MatriX), die keine Zündflamme haben.
- Aus: 0 % lässt die **Zündflamme brennen**, der Kamin bleibt an – passend für Gas-Kamine (gilt auch, wenn der Thermostat herunterregelt).

Gilt für die Flammenhöhen-Entität, Szenen und Automationen.

---

### 📈 Hersteller-Verhalten
Ein paar Eigenheiten des ITC-Controllers, die die Integration ausgleicht bzw. dokumentiert:

- **Zünden:** Direkt nach dem Zünden übernimmt der Controller eingehende Befehle manchmal erst verspätet und fällt auf seine Werkseinstellung (100 %, breit) zurück. Die Integration sendet die gewählte Flammenhöhe und Breite deshalb nach dem Zünden automatisch erneut (bis zu 2-mal innerhalb von 90 Sekunden).
- **Breite ändern:** Beim Wechsel zwischen schmal und breit stellt der Controller die Flammenhöhe selbst auf 100 %. Die Integration sendet danach automatisch die zuletzt gewählte Flammenhöhe. Ob „Breit + 25 %“ dauerhaft unterstützt wird, hängt vom Gerät ab.

---

### 🧩 Entitäten

### 🧩 Entitäten

| Plattform | Entität(en) | Zweck |
|---|---|---|
| `switch` | Kamin, Zündflamme, Stufe 1–4, Schmal, Breit | Schalten |
| `number` | Flammenhöhe | 0–100 % in 25-%-Schritten |
| `select` | Flammenbreite | Schmal / Breit |
| `climate` | Thermostat | Regelt Flammenhöhe nach Raumtemperatur |
| `sensor` | Raumtemperatur, Installer-Info | Status |

> *Level-, Pilot- und Schmal/Breit-Schalter bleiben für bestehende Automationen verfügbar, sind aber standardmäßig deaktiviert – die Flammenhöhen- und Flammenbreite-Entitäten decken sie ab. Aktivierbar in der Geräteansicht.*

---

### 🎛️ Kamin-Karte
Die Integration bringt eine eigene Karte mit: Drehregler für die Flammenhöhe, Schmal/Breit, Ein/Aus (gedrückt halten) und Thermostat – auf Deutsch oder Englisch, je nach HA-Sprache. Solange der Kamin aus ist, ist der Drehregler gesperrt (kein versehentliches Zünden).

Die Karte wird beim Einrichten **automatisch als Ressource registriert**. Nur bei Lovelace im YAML-Modus bitte ergänzen:

```yaml
lovelace:
  resources:
    - url: /faber_itc_card/faber-itc-card.js
      type: module
```

Karte hinzufügen:

```yaml
type: custom:faber-itc-card
# optional, bei mehreren Kaminen:
# device_id: <DEVICE_ID>
# name: Kamin
```

---

### 🎨 Tile-Dashboard (optional)
Wer lieber die Standard-Tile-Card nutzt, findet hier ein komplettes Dashboard-Beispiel (Geräte-ID ersetzen):

<details>
<summary>Dashboard-YAML anzeigen</summary>

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: switch.<YOUR_DEVICE_ID>_fireplace
    name:
      type: device
    show_entity_picture: false
    hide_state: false
    state_content: hint
    vertical: false
    tap_action:
      action: none
    hold_action:
      action: toggle
    icon_tap_action:
      action: none
    features_position: inline
  - type: grid
    columns: 5
    square: false
    cards:
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_pilot_flame
        name:
          type: entity
        color: light-blue
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_1
        name:
          type: entity
        color: yellow
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_2
        name:
          type: entity
        color: amber
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_3
        name:
          type: entity
        color: orange
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_4
        name:
          type: entity
        color: red
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
  - square: false
    type: grid
    cards:
      - type: tile
        entity: sensor.<YOUR_DEVICE_ID>_installer
        name: " "
        icon: mdi:campfire
        color: disabled
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: none
        hold_action:
          action: none
        double_tap_action:
          action: none
        icon_tap_action:
          action: none
        icon_hold_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_narrow
        name:
          type: entity
        color: blue
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_wide
        name:
          type: entity
        color: indigo
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: sensor.<YOUR_DEVICE_ID>_installer
        name: " "
        icon: mdi:campfire
        color: disabled
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: none
        hold_action:
          action: none
        double_tap_action:
          action: none
        icon_tap_action:
          action: none
        icon_hold_action:
          action: none
        features_position: bottom
    columns: 4
  - type: tile
    entity: sensor.<YOUR_DEVICE_ID>_temperature
    name:
      type: entity
    color: blue-grey
    vertical: false
    features:
      - type: trend-graph
        hours_to_show: 8
    features_position: bottom
```

</details>

---

### 🧯 Sicherheit
Kamine sind sicherheitsrelevante Geräte. Diese Integration basiert auf Reverse-Engineering und ist inoffiziell – Nutzung auf eigene Gefahr. Lass den Kamin nie unbeaufsichtigt brennen.

*Getestet mit: Faber Aspect Premium RD L (M4435200) · Faber e-MatriX (Community-Bestätigung)*

---

# 🔥 Faber ITC for Home Assistant

Control your Faber fireplace **fully locally** via Home Assistant – fast, reliable, no cloud. The integration talks directly to the ITC controller via TCP (port 58779).

Compatible with every fireplace using the **Faber ITC control unit** – that includes **gas fireplaces** (e.g. the Faber Aspect Premium) as well as **e-MatriX electric fireplaces** (confirmed by the community ([#1](https://github.com/konkz/home-assistant-faber-itc/issues/1), thanks @daan04):

> **Note on the Faber brand:** The Faber brand has been discontinued – Faber products are no longer manufactured (faberfires.com). The Faber e-MatriX continues as **Dimplex e-MatriX** under the Dimplex brand. Whether the integration works with the successor devices is **unverified** – further development for them should happen in a separate repository by community members who own one.

---

### ✨ Features
- **Auto-discovery:** the controller is found automatically on your network.
- **On/off:** switch the fireplace incl. ignition / shutdown status.
- **Flame control:** 5 levels incl. permanent pilot flame, burner narrow/wide.
- **Flame height in percent:** `number` entity (0–100 % in 25 % steps). 0 % = off; an off fireplace ignites and then applies the chosen height.
- **Thermostat:** `climate` entity regulating flame height by room temperature. It never ignites or turns off the fireplace by itself and steps back when someone changes the flame manually.
- **Slow feedback handled:** the controller reports new states only after up to 40 s – the UI shows "Igniting …" / "Turning off …" or the requested value instead of jumping back.
- **Custom card:** `custom:faber-itc-card` with a dial (see below).

---

### 📦 Installation

> Requires Home Assistant **2026.11 or newer**.

**Home Assistant Marketplace** (Home Assistant 2026.11+; replaces HACS): the repo is not in the catalog, so add it once as a custom repository:

1. Open **Settings → Marketplace** (admins only; the first time, HA sets up a read-only GitHub connection).
2. Select **Add from link** in the upper-right corner.
3. Enter the GitHub link:

```
https://github.com/konkz/home-assistant-faber-itc
```
4. Select **Add** – the type (integration) is detected automatically; if asked, choose **Integration**.
5. Open the repository → **Install**. If a restart is needed, Home Assistant will tell you (the repair can restart it for you).

**Older Home Assistant versions (up to 2026.10):** keep using HACS – three-dots menu → "Custom repositories" → enter the URL above, category **Integration** → download → restart Home Assistant.

**Manual:** copy the `custom_components/faber_itc` folder into your HA directory and restart.

---

### ⚙️ Setup
1. Open **Settings → Devices & Services**.
2. The integration is discovered automatically – or "Add" → search **Faber ITC**.
3. Confirm, done. ✅

---

### 🎛️ Options

Under **Settings > Devices & Services > Faber ITC > Configure**:

- **"0 % turns the fireplace off"** (default **on**): flame height 0 % turns the fireplace completely off – correct for electric fireplaces (e.g. e-MatriX), which have no pilot flame.
- Off: 0 % keeps the **pilot flame** burning and the fireplace stays on – for gas fireplaces (also applies when the thermostat modulates down).

Applies to the flame height entity, scenes and automations.

---

### 📈 Manufacturer behavior
A few quirks of the ITC controller that the integration works around / documents:

- **Ignition:** Right after ignition the controller sometimes accepts commands late and falls back to its factory default (100 %, wide). The integration therefore automatically re-sends the chosen flame height and width after ignition (up to 2 times within 90 seconds).
- **Width change:** Switching between narrow and wide makes the controller set the flame height to 100 % by itself. The integration automatically re-sends the last chosen flame height. Whether "wide + 25 %" is permanently supported depends on the device.

---

### 🧩 Entities

### 🧩 Entities

| Platform | Entity | Purpose |
|---|---|---|
| `switch` | Fireplace, pilot flame, level 1–4, narrow, wide | Switching |
| `number` | Flame height | 0–100 % in 25 % steps |
| `select` | Flame width | Narrow / wide |
| `climate` | Thermostat | Regulates flame height by room temperature |
| `sensor` | Room temperature, installer info | Status |

> *Level, pilot and narrow/wide switches remain available for existing automations but are disabled by default – the flame height and flame width entities cover them. Enable them in the device view.*

---

### 🎛️ Fireplace card
The integration ships its own card: dial for flame height, narrow/wide, on/off (press and hold) and thermostat – German or English depending on your HA language. While the fireplace is off, the dial is locked (no accidental ignition).

The card is **registered automatically as a resource** during setup. Only if Lovelace runs in YAML mode, add it manually:

```yaml
lovelace:
  resources:
    - url: /faber_itc_card/faber-itc-card.js
      type: module
```

Add the card:

```yaml
type: custom:faber-itc-card
# optional, with several fireplaces:
# device_id: <DEVICE_ID>
# name: Fireplace
```

---

### 🎨 Tile dashboard (optional)
If you prefer the standard tile card, here is a complete dashboard example (replace the device ID):

<details>
<summary>Show dashboard YAML</summary>

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: switch.<YOUR_DEVICE_ID>_fireplace
    name:
      type: device
    show_entity_picture: false
    hide_state: false
    state_content: hint
    vertical: false
    tap_action:
      action: none
    hold_action:
      action: toggle
    icon_tap_action:
      action: none
    features_position: inline
  - type: grid
    columns: 5
    square: false
    cards:
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_pilot_flame
        name:
          type: entity
        color: light-blue
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_1
        name:
          type: entity
        color: yellow
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_2
        name:
          type: entity
        color: amber
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_3
        name:
          type: entity
        color: orange
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_level_4
        name:
          type: entity
        color: red
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
  - square: false
    type: grid
    cards:
      - type: tile
        entity: sensor.<YOUR_DEVICE_ID>_installer
        name: " "
        icon: mdi:campfire
        color: disabled
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: none
        hold_action:
          action: none
        double_tap_action:
          action: none
        icon_tap_action:
          action: none
        icon_hold_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_narrow
        name:
          type: entity
        color: blue
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: switch.<YOUR_DEVICE_ID>_wide
        name:
          type: entity
        color: indigo
        hide_state: true
        vertical: true
        tap_action:
          action: toggle
        icon_tap_action:
          action: none
        features_position: bottom
      - type: tile
        entity: sensor.<YOUR_DEVICE_ID>_installer
        name: " "
        icon: mdi:campfire
        color: disabled
        show_entity_picture: false
        hide_state: true
        vertical: true
        tap_action:
          action: none
        hold_action:
          action: none
        double_tap_action:
          action: none
        icon_tap_action:
          action: none
        icon_hold_action:
          action: none
        features_position: bottom
    columns: 4
  - type: tile
    entity: sensor.<YOUR_DEVICE_ID>_temperature
    name:
      type: entity
    color: blue-grey
    vertical: false
    features:
      - type: trend-graph
        hours_to_show: 8
    features_position: bottom
```

</details>

---

### 🧯 Safety
Fireplaces are safety-relevant appliances. This integration is based on reverse engineering and unofficial – use at your own risk. Never leave a burning fireplace unattended.

*Tested with: Faber Aspect Premium RD L (M4435200) · Faber e-MatriX (community confirmed)*
